# Mosaic

**一个仓库，四块内容：车辆算法工程、平台工程、语言学习、路线文档。**

## 仓库结构

```text
Mosaic
├── vehicle-data/ … projects/    车辆算法工程：9 个领域目录
├── engineering/                 平台工程：AI 平台 + 数据平台
├── languages/                   语言学习：6 门语言 + Tenet + 书单
└── roadmap/                     路线文档：ph01 车辆路线、ph02 能力系列
```

## 车辆算法工程（根目录 9 个目录）

按三年路线（36 个月 / 12 个季度）组织的工程目录，目录不带序号、按依赖顺序排列。路线主文档：[智能电动车算法技术成长路线.md](roadmap/ph01-路线图/智能电动车算法技术成长路线.md)，另有[技术全景](roadmap/ph01-路线图/智能电动车算法技术全景.md)与[路线图总览](roadmap/ph01-路线图/智能电动车算法成长路线图.png)。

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

两篇长文，各自「设计 + 验收」：[AI 平台](engineering/ai-platform/ai-platform.md)（D0–D10，11 段）与[数据平台](engineering/data-platform/data-platform.md)（D0–D12，13 段）。当前只有设计，24 个阶段 0 个完成，实现代码不在仓库。

## 语言学习（[`languages/`](languages/)）

三条路线：学（6 门语言 × 126 阶段）、析（语言设计解剖）、合（Tenet 语言与 3 个编译器，2405 项测试），外加一份[计算机经典书单](languages/books/CS计算机经典书籍集.md)。

## 路线文档（[`roadmap/`](roadmap/)）

- [`ph01-路线图/`](roadmap/ph01-路线图/)：车辆算法三年成长路线、技术全景、路线图总览；
- [`ph02-AI能力/`](roadmap/ph02-AI能力/)：「从个人 AI 能力到企业底座」五篇（个人 → FDE → 企业 → 数据底座 → 一人公司）。

## 怎么用

1. **走车辆算法**：读成长路线确定季度 → 进对应能力块 README → 综合项目放 `projects/`；
2. **做平台**：读 `engineering/` 两篇的设计与验收口径；
3. **学语言**：从 `languages/` 的六条路线进入。

## 校验

| 域 | 命令 |
|---|---|
| Tenet 编译器 | `make test`（cpp、arm64）、`cargo test`（rs） |
| 语言文档站 | `npm run build`（`languages/website`） |

文档的断链与索引覆盖为人工检查；`engineering/` 目前只有设计，没有可跑代码。

## 约定

- 目录不加 `01-` 之类序号，顺序靠依赖关系保证。
- 每个目录一篇 README；没有可运行示例与指标的项目不算完成。
- 状态以各目录 README 为准，未实现的不按「已跑通」叙述。
