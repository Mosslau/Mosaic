# Lattice

**一个仓库，四块内容：车辆算法工程、平台工程、语言学习、路线文档。**

## 仓库结构

```text
Lattice
├── vehicle-data/ … projects/    车辆算法工程：9 个领域目录
├── engineering/                 平台工程：6 平台 + 1 份规范
├── languages/                   语言学习：6 门语言 + Tenet + 书单
├── scripts/                     校验脚本（proto 描述符完整性）
└── roadmap/                     路线文档：ph01 车辆路线、ph02 能力系列
```

## 车辆算法工程（根目录 9 个目录）

按三年路线（36 个月 / 12 个季度）组织的工程目录。路线主文档：[智能电动车算法技术成长路线.md](roadmap/ph01-路线图/智能电动车算法技术成长路线.md)，另有[技术全景](roadmap/ph01-路线图/智能电动车算法技术全景.md)与[路线图总览](roadmap/ph01-路线图/智能电动车算法成长路线图.png)。

| 能力块 | 目录 | 主题 | 对应季度 |
|---|---|---|---|
| 车辆数据 | [vehicle-data/](vehicle-data/) | CAN、BMS、GPS、DTC、时序 | 第 1 季度 |
| 数学基础 | [mathematics/](mathematics/) | 线性代数、统计、概率、优化 | 第 1 季度 |
| 机器学习 | [machine-learning/](machine-learning/) | 回归、分类、聚类、异常检测 | 第 2 季度 |
| 车辆算法 | [vehicle-algorithms/](vehicle-algorithms/) | 驾驶行为、能耗、电池、诊断、健康 | 第 3–4、7 季度 |
| 深度学习 | [deep-learning/](deep-learning/) | PyTorch、CNN、LSTM、TCN、Transformer | 第 5–6 季度 |
| 车辆 AI | [vehicle-ai/](vehicle-ai/) | 时序 AI、多模态、Agent、评估 | 第 6、8 季度 |
| 嵌入式与端侧 AI | [embedded-ai/](embedded-ai/) | C++、Linux、ARM、ONNX、量化 | 第 9–10 季度 |
| 汽车电子与架构 | [automotive/](automotive/) | CAN、AUTOSAR、ECU、整车架构 | 第 11 季度 |
| 项目 | [projects/](projects/) | 能耗、诊断、电池、Agent、端侧 | 贯穿 |

每个目录（含子目录）一篇 README，固定三节：**学什么 / 产出 / 验收**；跨能力块的项目统一放 [projects/](projects/)。

## 平台工程（[`engineering/`](engineering/)）

按 ph01 路线组织成 **6 个平台 + 1 份公共规范**：[统一门户](engineering/platforms/portal-platform/README.md)（接入，P0–P3）、[4 个业务平台](engineering/platforms/)（数据 V0–V3 / 模型 M0–M4 / 应用 A0–A3 / 部署 E0–E3）、[云边协同平台](engineering/platforms/vehicle-system-platform/README.md)（集成，S0–S1）、[公共规范](engineering/common/README.md)（C0–C3，含 IdP）。共 27 个阶段，当前只有设计，0 个完成。

## 语言学习（[`languages/`](languages/)）

三条路线：学（6 门语言 × 126 阶段）、析（语言设计解剖）、合（Tenet 语言与 3 个编译器，2405 项测试），外加一份[计算机经典书单](languages/books/CS计算机经典书籍集.md)。

## 路线文档（[`roadmap/`](roadmap/)）

[`ph01-路线图/`](roadmap/ph01-路线图/)：车辆算法三年成长路线、技术全景、路线图总览；与[`ph02-AI能力/`](roadmap/ph02-AI能力/)：「从个人 AI 能力到企业底座」五篇（个人 → FDE → 企业 → 数据底座 → 一人公司）。

## 仓库校验

```bash
python3 scripts/check-proto-rawdesc.py
```

逐个解析 `*.pb.go` 内嵌的 protobuf 描述符，验证三件事：长度前缀自洽、`go_package` 与同目录 `.proto` 一致、`go_package` 导入路径与模块布局一致。这类损坏编译时发现不了，只在运行期 `init` 解析描述符时 panic——改过 `.proto` 或批量改过模块路径后跑一遍。

