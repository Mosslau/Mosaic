# Mosaic

**智能电动车算法路线 + 工程系统 + 语言笔记，放在同一个仓库。**

## 仓库结构

```text
vehicle-data/ … projects/   Vehicle-AI-Path 的 9 个能力块（见下）
engineering/                两个平台的设计与验收口径
languages/                  6 门语言学习路线 + Tenet + 书单
roadmap/                    ph01 车辆路线文档、ph02 能力系列
```

## Vehicle-AI-Path

智能电动车算法三年路线（36 个月 / 12 个季度）的工程化目录。目录不带序号，按依赖顺序排列；路线主文档见 [智能电动车算法技术成长路线.md](roadmap/ph01-路线图/智能电动车算法技术成长路线.md)，另有[技术全景](roadmap/ph01-路线图/智能电动车算法技术全景.md)与[路线图总览](roadmap/ph01-路线图/智能电动车算法成长路线图.png)。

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

## 其他部分

| 部分 | 目录 | 内容 | 状态 |
|---|---|---|---|
| 开发语言 | [`languages/`](languages/) | 学（6 语言 × 126 阶段）/ 析（语言设计解剖）/ 合（Tenet + 3 编译器）+ 书单 | 已建成（Tenet 2405 项测试） |
| 路线图 | [`roadmap/`](roadmap/) | ph01 车辆路线文档；ph02「从个人 AI 能力到企业底座」五篇 | 文档完成 |
| 工程系统 | [`engineering/`](engineering/) | [AI 平台](engineering/ai-platform/ai-platform.md) D0–D10 + [数据平台](engineering/data-platform/data-platform.md) D0–D12 | 只有设计，0/24 |

## 怎么用

1. **走车辆算法**：读成长路线确定季度 → 进对应能力块 README → 综合项目放 `projects/`；
2. **做工程**：读 `engineering/` 两篇（设计与验收口径，代码不在仓库）；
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
