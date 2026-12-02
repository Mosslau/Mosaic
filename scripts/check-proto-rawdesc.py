#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验 *.pb.go 内嵌描述符（rawDesc）的完整性与 go_package 一致性。

背景：protoc-gen-go 会把 FileDescriptorProto 序列化成一个 Go 字符串常量
`file_xxx_proto_rawDesc`，里面是带嵌套 varint 长度前缀的二进制数据。若用文本
替换修改其中的字符串（例如改 `option go_package` 的模块路径），长度前缀不会
自动更新，文件仍能编译，但运行期包 init 解析描述符时会 panic：

    proto: cannot parse invalid wire-format data

本脚本不依赖 protobuf 库，直接按 wire format 解析每个 rawDesc，检查：

1. 整个描述符能被完整、无残留地解析（长度前缀是否自洽）；
2. 描述符里的 go_package 与同目录 *.proto 的 `option go_package` 一致
   （改 proto 后忘记重新生成也能发现）；
3. go_package 的导入路径与最近一级 go.mod 的 module + 相对目录一致
   （模块改名后残留旧路径能发现；可用 --no-module-check 关闭）。

用法：
    python3 scripts/check-proto-rawdesc.py            # 扫描整个仓库
    python3 scripts/check-proto-rawdesc.py path/...   # 只扫描指定文件/目录

退出码：0 = 全部通过；1 = 有失败项。
"""

import os
import re
import sys

SKIP_DIRS = {'.git', 'node_modules', 'vendor'}
SIMPLE_ESCAPES = {
    'a': 0x07, 'b': 0x08, 'f': 0x0C, 'n': 0x0A, 'r': 0x0D,
    't': 0x09, 'v': 0x0B, '\\': 0x5C, '"': 0x22, "'": 0x27,
}


class CheckError(Exception):
    pass


def decode_go_string(literal):
    """把 Go 解释型字符串字面量的内容（不含引号）解码成 bytes。"""
    out = bytearray()
    i, n = 0, len(literal)
    while i < n:
        ch = literal[i]
        if ch != '\\':
            out += ch.encode('utf-8')
            i += 1
            continue
        i += 1
        if i >= n:
            raise CheckError('字符串字面量以孤立的反斜杠结尾')
        esc = literal[i]
        if esc == 'x':
            out.append(int(literal[i + 1:i + 3], 16))
            i += 3
        elif esc in '01234567':
            j = i
            while j < n and j < i + 3 and literal[j] in '01234567':
                j += 1
            out.append(int(literal[i:j], 8))
            i = j
        elif esc == 'u':
            out += chr(int(literal[i + 1:i + 5], 16)).encode('utf-8')
            i += 5
        elif esc == 'U':
            out += chr(int(literal[i + 1:i + 9], 16)).encode('utf-8')
            i += 9
        elif esc in SIMPLE_ESCAPES:
            out.append(SIMPLE_ESCAPES[esc])
            i += 1
        else:
            raise CheckError(f'无法识别的转义序列 \\{esc}')
    return bytes(out)


def extract_raw_desc(path):
    """从 *.pb.go 取 rawDesc 字节；没有 rawDesc 的文件（如 *_grpc.pb.go）返回 None。"""
    with open(path, encoding='utf-8', errors='replace') as fh:
        src = fh.read()
    m = re.search(r'const\s+\w+_rawDesc\s*=\s*(.*?)(?:\n\n|\Z)', src, re.S)
    if not m:
        return None
    literals = re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1))
    if not literals:
        raise CheckError('rawDesc 常量里没有字符串字面量')
    return decode_go_string(''.join(literals))


def read_varint(buf, pos, end=None):
    end = len(buf) if end is None else end
    value = shift = 0
    while True:
        if pos >= end:
            raise CheckError(f'varint 截断（偏移 {pos}）')
        byte = buf[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return value, pos
        shift += 7
        if shift > 63:
            raise CheckError(f'varint 过长（偏移 {pos}）')


def iter_fields(buf, start=0, end=None):
    """按 wire format 逐个产出 (字段号, wire type, 值)；长度类字段的值是 bytes。"""
    end = len(buf) if end is None else end
    pos = start
    while pos < end:
        key, pos = read_varint(buf, pos, end)
        field, wire = key >> 3, key & 0x7
        if field == 0:
            raise CheckError(f'非法字段号 0（偏移 {pos}）')
        if wire == 0:
            value, pos = read_varint(buf, pos, end)
        elif wire == 2:
            length, pos = read_varint(buf, pos, end)
            if pos + length > end:
                raise CheckError(
                    f'字段 {field} 声明长度 {length}，但只剩 {end - pos} 字节（偏移 {pos}）')
            value = buf[pos:pos + length]
            pos += length
        elif wire == 5:
            if pos + 4 > end:
                raise CheckError(f'字段 {field} 的 fixed32 越界（偏移 {pos}）')
            value = buf[pos:pos + 4]
            pos += 4
        elif wire == 1:
            if pos + 8 > end:
                raise CheckError(f'字段 {field} 的 fixed64 越界（偏移 {pos}）')
            value = buf[pos:pos + 8]
            pos += 8
        else:
            raise CheckError(f'字段 {field} 的 wire type {wire} 非法（偏移 {pos}）')
        yield field, wire, value
    if pos != end:
        raise CheckError(f'解析在 {pos} 结束，但消息长度是 {end}')


def parse_descriptor(raw):
    """解析 FileDescriptorProto，返回关注的字段。"""
    info = {'name': None, 'package': None, 'syntax': None, 'go_package': None}
    for field, wire, value in iter_fields(raw):
        if field == 1 and wire == 2:
            info['name'] = value.decode('utf-8', 'replace')
        elif field == 2 and wire == 2:
            info['package'] = value.decode('utf-8', 'replace')
        elif field == 12 and wire == 2:
            info['syntax'] = value.decode('utf-8', 'replace')
        elif field == 8 and wire == 2:            # FileOptions
            for opt_field, opt_wire, opt_value in iter_fields(value):
                if opt_field == 11 and opt_wire == 2:   # go_package
                    info['go_package'] = opt_value.decode('utf-8', 'replace')
    return info


def read_proto_go_package(proto_path):
    with open(proto_path, encoding='utf-8', errors='replace') as fh:
        src = fh.read()
    m = re.search(r'option\s+go_package\s*=\s*(["\'])(.*?)\1\s*;', src)
    return m.group(2) if m else None


def nearest_module(path):
    """向上找到最近的 go.mod，返回 (module 路径, 模块根目录)。"""
    cur = os.path.dirname(os.path.abspath(path))
    while True:
        gomod = os.path.join(cur, 'go.mod')
        if os.path.isfile(gomod):
            with open(gomod, encoding='utf-8', errors='replace') as fh:
                m = re.search(r'^module\s+(\S+)', fh.read(), re.M)
            return (m.group(1) if m else None), cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None, None
        cur = parent


def check_file(path, module_check=True):
    """检查单个 *.pb.go，返回 (是否通过, 说明)。"""
    raw = extract_raw_desc(path)
    if raw is None:
        return None, '无 rawDesc'
    info = parse_descriptor(raw)
    go_pkg = info['go_package']
    if not go_pkg:
        raise CheckError('描述符里没有 go_package')

    notes = [f'go_package={go_pkg}']

    proto_path = re.sub(r'\.pb\.go$', '.proto', path)
    if os.path.isfile(proto_path):
        proto_pkg = read_proto_go_package(proto_path)
        if proto_pkg is None:
            raise CheckError(f'{os.path.basename(proto_path)} 里没有 option go_package')
        if proto_pkg != go_pkg:
            raise CheckError(
                '与 .proto 不一致：'
                f'描述符为 {go_pkg!r}，{os.path.basename(proto_path)} 为 {proto_pkg!r}；'
                '请重新生成')
    else:
        notes.append('未找到同名 .proto，仅校验了描述符本身')

    if module_check:
        module, mod_root = nearest_module(path)
        if module:
            rel_dir = os.path.relpath(os.path.dirname(os.path.abspath(path)), mod_root)
            import_path = go_pkg.split(';', 1)[0]
            expected = module if rel_dir == '.' else f'{module}/{rel_dir.replace(os.sep, "/")}'
            if import_path != expected:
                raise CheckError(
                    f'go_package 路径 {import_path!r} 与模块布局不符，应为 {expected!r}')

    return True, '，'.join(notes)


def collect_targets(argv):
    if argv:
        targets = []
        for arg in argv:
            if os.path.isdir(arg):
                for dirpath, dirnames, filenames in os.walk(arg):
                    dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
                    targets += [os.path.join(dirpath, f) for f in filenames if f.endswith('.pb.go')]
            else:
                targets.append(arg)
        return targets
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    targets = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        targets += [os.path.join(dirpath, f) for f in filenames if f.endswith('.pb.go')]
    return targets


def main(argv):
    module_check = '--no-module-check' not in argv
    argv = [a for a in argv if a != '--no-module-check']
    targets = sorted(collect_targets(argv))
    if not targets:
        print('check-proto-rawdesc: 没有找到 *.pb.go')
        return 0

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    failures = 0
    checked = 0
    for path in targets:
        rel = os.path.relpath(path, root)
        if rel.startswith('..'):
            rel = os.path.abspath(path)
        try:
            status, note = check_file(path, module_check)
        except CheckError as exc:
            failures += 1
            print(f'  FAIL  {rel}\n        {exc}')
            continue
        if status is None:
            print(f'  skip  {rel}  ({note})')
            continue
        checked += 1
        print(f'  ok    {rel}  ({note})')

    print(f'\ncheck-proto-rawdesc: 校验 {checked} 个描述符，失败 {failures} 个')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
