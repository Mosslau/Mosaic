# languages —— 开发语言部分（独立仓）

Lattice 内的**独立仓**：自带站点与构建（[`website/`](website/)），文档只引用本目录，与车辆主线（`roadmap/`、9 个领域目录、`engineering/`）无交叉引用，可整体拆出。三条**并列**主线，对应「学 → 析 → 合」，外加一份书单：

> 引用纪律：本目录文档只链接 `languages/` 内部的文件，不引用仓库其他目录；跨域串联由上层 README 负责。站点内容里的 `/studies/` 这类绝对路径是 VitePress 站内路由，不是仓库路径。

| 目录 | 主线 | 内容 |
|---|---|---|
| `studies/` | 学 | 6 门主流语言 × 126 个阶段的系统化学习路线 |
| `analysis/` | 析 | 语言设计解剖：C++ / Java / Python / Rust 的机制对比 |
| `tenet/` | 合 | Tenet 语言设计与 3 个编译器实现（cpp / rs / arm64） |
| `books/` | 书 | 计算机经典书单：基础 / 网络 / 算法 / 操作系统 / 编译原理等 |

## books —— 计算机经典书单

[`books/CS计算机经典书籍集.md`](books/CS计算机经典书籍集.md)：按计算机基础 / 网络 / 数据结构与算法 / 操作系统 / 编译原理等方向整理的书单，配合 `studies/` 的阶段使用。

## studies —— 六门语言的学习路线

| 语言 | 路线文档 | 阶段数 |
|---|---|---|
| C | [`studies/c/c.md`](studies/c/c.md) | 16 |
| C++ | [`studies/cpp/cpp.md`](studies/cpp/cpp.md) | 23 |
| Go | [`studies/go/go.md`](studies/go/go.md) | 21 |
| Java | [`studies/java/java.md`](studies/java/java.md) | 23 |
| Python | [`studies/py/python.md`](studies/py/python.md) | 18 |
| Rust | [`studies/rs/rust.md`](studies/rs/rust.md) | 25 |
| **合计** | | **126** |

每个阶段目录（`studies/<语言>/ph<NN>-<slug>/`）固定四层交付物：

```
ph<NN>-<slug>/
├── <NN>-<slug>.md    知识文档
├── examples/         示例代码
├── exercises/        代码练习
└── project/          综合项目
```

## 文档站

本域的 VitePress 站点在 [`website/`](website/)，内容真源就是 `studies/`、`analysis/`、`tenet/` 三个目录。

```bash
cd languages/website && npm run build
```

## 写作规范

`languages/studies/` 下所有文档遵循同一套笔记规范（阶段划分、两篇式 README、可视化素材、练习与题解分离、迁移项目）；`analysis/` 与 `tenet/` 不在其列。
