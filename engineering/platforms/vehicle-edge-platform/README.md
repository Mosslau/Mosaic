# 车端部署平台（Vehicle Edge Platform）

> 单元 VEP · 承接 [embedded-ai](../../../embedded-ai/README.md)、[automotive](../../../automotive/README.md) · ph01 原名 **Vehicle Edge AI**（部署侧） · 状态 **⬜ 0/4**（设计，无实现）
> 上游 [模型平台](../vehicle-model-platform/README.md) ｜ 下游 [协同平台](../vehicle-system-platform/README.md)、车端 ｜ 总图 [engineering](../../README.md)

## 1. 一句话与边界

一句话：**模型怎么上车**——把云端模型变成车上能跑、能测、能回滚的包。

| 做 | 不做 |
|---|---|
| PyTorch → ONNX → INT8 转换与量化 | 模型训练、评估口径 |
| C++ 端侧运行时、信号接口、实时处理 | 数据湖、特征工程 |
| 端侧指标（延迟/内存/功耗/精度/稳定性） | 知识检索、Agent |
| 模型包、签名、下发申请、回滚 | 云端算力调度 |

## 2. 承接路线

| 季度 · 项目 | 路线原句（节选） | 本平台接哪一段 |
|---|---|---|
| Q9 · I | 「读取车辆时序数据、解析信号、数据窗口、特征计算、滑动窗口、多线程处理、实时异常识别、日志、性能测试」 | E1 运行时 |
| Q10 · J | 「ONNX、TensorRT、OpenVINO、LiteRT、NCNN、Quantization、Pruning、Distillation、Profiling」；「ONNX 导出、INT8 量化、C++ 推理程序、Linux 部署、延迟测试、内存测试、精度对比」 | E0、E1、E2 |
| Q11 · K | 「模拟车辆信号输入、CAN 解析、信号缓存、实时特征计算、端侧模型推理、异常识别、AI 结果输出」 | E1、E2 |
| Q12 · L（车端） | 「C++ 数据处理、Linux、车辆信号接口、实时数据处理、AI 推理、异常识别、模型管理、数据反馈」 | E3 |

> 项目 K 的「数据上传、车云通信」不归本平台，归[协同平台](../vehicle-system-platform/README.md)。

## 3. 架构

```text
ModelRef ─▶ 转换（PyTorch → ONNX）─▶ 量化（INT8）─▶ 包（manifest / sha256 / 签名）
                                                          │
                                                          ▼
                                                 端侧运行时（C++ / ONNX Runtime）
                                                          │
                                     指标（延迟 / 内存 / 功耗 / 精度）─▶ TelemetryRef
                                                          │
                                                 下发（经协同系统）─▶ DeployRef
```

## 4. 契约

| 方向 | 契约 | 说明 |
|---|---|---|
| 输入 | `ModelRef` | 只拉已评估、已晋级到 staging/prod 的模型 |
| 输出 | `ModelPackage` | 含输入/输出规格、量化方式、校验和、manifest |
| 下发 | `DeployRef`（协同系统写） | 本平台只生产包，不直接决定发哪台车 |
| 回流 | `TelemetryRef`（车端 → 协同） | 端侧指标与异常 |

## 5. 阶段与验收

| 段 | 能力 | 验收 | 挂项目 |
|---|---|---|---|
| **E0** | 转换与量化 | E0-1 ONNX 输出与 PyTorch 对齐（误差在阈值内）· E0-2 INT8 量化后精度下降 ≤ 1 个百分点 · E0-3 包校验（sha256 + 签名）通过 | J |
| **E1** | 端侧运行时 | E1-1 回放一份 CAN 流做实时推理 · E1-2 资源上限内运行（内存/CPU）· E1-3 输入异常时降级而不是崩溃 | I、J、K |
| **E2** | 端侧指标 | E2-1 指标表（延迟/内存/功耗/精度/稳定性）· E2-2 与云端模型对比报告 | J、K |
| **E3** | 下发与回流 | E3-1 包经协同系统下发到目标批次 · E3-2 回滚到上一版本 · E3-3 遥测按 `TelemetryRef` 回传 | K、L |

## 6. 接入门户

| 项 | 值 |
|---|---|
| 门户路由 | `/edge/*` |
| 子应用 | 独立构建，注册到门户的 `apps.json` |
| 登录 / 登出 | 由[门户 P1](../portal-platform/README.md) 统一处理；本平台不实现登录页 |
| `client_id` / 角色 | `vep` / `edge-operator`、`edge-admin`（配置见[公共规范 C3](../../common/README.md)） |
| 服务账号 | `svc-vep`（`model:read`）；下发动作由 `svc-vsys` 执行 |
| 设备身份 | **不走 SSO**：设备证书 + mTLS；`device_id` 写入 `TelemetryRef` |

**依赖与适配（公共规范）**：

| 依赖 | 本平台实现 |
|---|---|
| token 校验 | `aud=vep`、`exp`、`edge-*` 角色 |
| 契约 SDK | `ModelPackage` 读写与校验和 |
| 设备与包 | mTLS 证书、包签名验签 |
| 日志 / trace | OTel 导出，复用规范的 trace 格式 |

## 7. 与相邻平台

- **模型平台**：拉 `ModelRef`，不训练；模型必须带 `EvalReport`。
- **协同系统**：包的灰度、下发、回滚由协同系统编排；本平台提供包与验签能力。
- **车端**：运行时与设备证书在车端；云端不持有车端私钥。

## 8. 选型与自研边界

| 层 | 集成 | 自研 |
|---|---|---|
| 转换 | PyTorch ONNX 导出、ONNX Runtime | 输入/输出规格与对齐测试 |
| 量化 | ONNX Runtime 量化工具、TensorRT / LiteRT（按目标硬件） | 精度回归集 |
| 运行时 | C++17、CMake、ONNX Runtime | 信号接口、实时处理、降级逻辑 |
| 安全 | mTLS、签名 | 包 manifest 与验签流程 |

## 9. 状态

| 项 | 值 |
|---|---|
| 段 | ⬜ 0/4 |
| 代码 | 无 |
| 下一步 | E0 + E1：拿项目 J 的时序异常模型做一次 ONNX + INT8 + C++ 回放 |
