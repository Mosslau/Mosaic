# Lattice

**一个仓库，四块内容：车辆算法工程、平台工程、路线文档，以及独立仓 `languages/`。**

> `languages/` 是独立仓：自带站点与构建、只引用本目录，与车辆主线（`roadmap/`、9 个领域目录、`engineering/`）无交叉引用，可整体拆出而不影响其他三块。其余三块共用一套「路线 → 领域目录 → 平台」骨架。

## 仓库结构

```text
Lattice
├── vehicle-data/ … projects/    车辆算法工程：9 个领域目录
├── engineering/                 平台工程：6 平台 + 1 份规范
├── roadmap/                     路线文档：ph01 车辆路线、ph02 能力系列
└── languages/                   独立仓：6 门语言 + Tenet + 书单 + 站点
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
| 项目 | [projects/](projects/) | A–K 验收物：时序、驾驶行为、能耗、诊断、电池、Agent、端侧 | 贯穿 |

每个目录（含子目录）一篇 README，固定三节：**学什么 / 产出 / 验收**；跨能力块的项目统一放 [projects/](projects/)。

## 路线对齐（季度 × 域目录 × 项目 × 平台段）

路线按季度写、目录按主题分、平台按职责拆；下表把它们与项目对齐。

| 季度 · 月 | 主题 | 域目录 | 项目 | 平台段 |
|---|---|---|---|---|
| Q1 · M1–3 | 数学基础 + Python + 车辆数据 | [mathematics/](mathematics/)、[vehicle-data/](vehicle-data/) | [A](projects/vehicle-data-analysis/) | V0–V1 |
| Q2 · M4–6 | 机器学习 | [machine-learning/](machine-learning/) | [B](projects/vehicle-driving-behavior/) | M0–M1 |
| Q3 · M7–9 | 时序算法 + 能耗 | [vehicle-algorithms/](vehicle-algorithms/) | [C](projects/vehicle-energy/) | V2–V3、M1–M2、M4 |
| Q4 · M10–12 | 故障算法 + ML 工程化 | [vehicle-algorithms/](vehicle-algorithms/) | [D](projects/vehicle-diagnostics/) | V2–V3、M1–M4 |
| Q5 · M13–15 | 深度学习基础 | [deep-learning/](deep-learning/) | [E](projects/vehicle-state-classification/) | M1 |
| Q6 · M16–18 | 车辆时序 AI | [vehicle-ai/](vehicle-ai/) | [F](projects/vehicle-anomaly-detection/) | M1–M2 |
| Q7 · M19–21 | 电池算法 + 车辆健康 | [vehicle-algorithms/](vehicle-algorithms/) | [G](projects/battery-ai/) | M1–M3 |
| Q8 · M22–24 | 多模态 + AI 工程 | [vehicle-ai/](vehicle-ai/) | [H](projects/vehicle-agent/) | M3–M4、A0–A3 |
| Q9 · M25–27 | C++ / Linux / 嵌入式 | [embedded-ai/](embedded-ai/) | [I](projects/cpp-vehicle-stream/) | E1 |
| Q10 · M28–30 | 部署与推理优化 | [embedded-ai/](embedded-ai/) | [J](projects/edge-ai/) | M2、M4、E0–E2 |
| Q11 · M31–33 | 汽车电子与架构 | [automotive/](automotive/) | [K](projects/vehicle-edge-system/) | E1–E3、S0 |
| Q12 · M34–36 | 车云协同 + 系统整合 | [projects/](projects/) | L | V3、A3、E3、S1 |

注：

- 平台段取自各平台「阶段与验收」表的「挂项目」列：V=数据、M=模型、A=应用、E=部署、S=协同；入口见[平台工程](engineering/)。
- 门户 P0–P3 与公共规范 C0–C3 贯穿全周期，不逐季挂载。
- 域目录按主题归口，同一目录跨季度复用（如 vehicle-algorithms 覆盖 Q3、Q4、Q7）。
- 项目 A–K 各挂一个季度并各有目录；项目 L 为跨季度集成，验收落在协同平台 S1，不单列目录（见 [projects/](projects/README.md)）。

逐季度的学习内容、平台段与季末演示物见[路线执行表](roadmap/ph01-路线图/智能电动车算法路线执行表.md)；全周期要哪些能力、各要到什么深度、什么时候补，见[技能地图](roadmap/ph01-路线图/智能电动车算法技能地图.md)；平台段验收以 [engineering](engineering/) 各平台文档为准。

## 平台工程（[`engineering/`](engineering/)）

按 ph01 路线组织成 **6 个平台 + 1 份公共规范**：[统一门户](engineering/platforms/portal-platform/README.md)（接入，P0–P3）、[4 个业务平台](engineering/platforms/)（数据 V0–V3 / 模型 M0–M4 / 应用 A0–A3 / 部署 E0–E3）、[云边协同平台](engineering/platforms/vehicle-system-platform/README.md)（集成，S0–S1）、[公共规范](engineering/common/README.md)（C0–C3，含 IdP）。共 27 个阶段，当前只有设计，0 个完成。企业里对应长什么样，见[企业版参照](engineering/企业版参照.md)。

## 语言学习（独立仓 [`languages/`](languages/)）

**独立仓**：自带 VitePress 站点与构建脚本（[languages/website/](languages/website/)），文档只引用本目录，与车辆主线无交叉，可整体拆出。

三条路线：学（6 门语言 × 126 阶段）、析（语言设计解剖）、合（Tenet 语言与 3 个编译器，2405 项测试），外加一份[计算机经典书单](languages/books/CS计算机经典书籍集.md)。

## 路线文档（[`roadmap/`](roadmap/)）

[`ph01-路线图/`](roadmap/ph01-路线图/)：车辆算法三年成长路线、技术全景、路线执行表、技能地图、路线图总览；与[`ph02-AI能力/`](roadmap/ph02-AI能力/)：「从个人 AI 能力到企业底座」五篇（个人 → FDE → 企业 → 数据底座 → 一人公司）。
