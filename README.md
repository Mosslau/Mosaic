# Lattice

**一个仓库，四块内容：车辆算法工程、平台工程、路线文档，以及独立仓 `languages/`。**

> `languages/` 是独立仓：自带站点与构建、只引用本目录，与车辆主线（`roadmap/`、9 个领域目录、`engineering/`）无交叉引用，可整体拆出而不影响其他三块。其余三块共用一套「路线 → 领域目录 → 平台」骨架。

## 云端和端侧如何协同

```bash
车端采集车辆信号
    ↓
TCU边缘计算和特征提取
    ↓
云端接入、Kafka和湖仓存储
    ↓
故障样本标注
    ↓
训练数据集构建
    ↓
AI模型训练
    ↓
模型评估和验证
    ↓
模型量化/压缩/转换
    ↓
模型签名与版本注册
    ↓
按车型和硬件灰度发布
    ↓
TCU模型OTA下载
    ↓
端侧模型推理
    ↓
上传推理结果、特征和异常样本
    ↓
云端监控准确率、召回率、误报率和漂移
    ↓
模型持续优化
```

## 车端与云端协同程序平台

```bash
统一门户平台
├──	微前端提供登录SSO
└── 导航与平台控制台入口

车端运行平台
├── TCU数据采集服务
├── 端侧特征计算服务
├── 端侧推理服务
├── 模型管理与模型OTA服务
├── 本地规则引擎
└── 本地缓存与安全服务

车联网中台 / TSP
├── 车辆资产与设备管理
├── MQTT/HTTPS接入
├── 车辆协议解析与信号映射
├── 车辆状态管理
├── 车辆指令服务
├── 固件/模型OTA服务
├── 故障与远程诊断
└── 设备安全与权限管理

数据中台
├── 车辆数据接入与数据集成
├── Kafka消息总线
├── 实时数据计算
├── 时序库存储
├── 数据湖仓
├── 数据质量管理
├── 数据资产与数据治理
└── 数据服务/API

算法中台
├── 故障样本标注
├── 样本集构建
├── 特征工程
├── 特征库
├── 模型训练平台
├── 模型评估平台
├── 模型转换与量化
├── 模型仓库
├── 模型发布与灰度
└── 模型效果监控

AI应用层
├── 电池健康预测
├── 电池异常检测
├── 电机故障预测
├── 续航预测
├── 车辆智能问诊
└── AI Agent
```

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

每个目录（含子目录）一篇 README，固定三节：学什么 / 产出 / 验收；跨能力块的项目统一放 [projects/](projects/)。

## 平台工程（[`engineering/`](engineering/)）

按 ph01 路线组织成 6 个平台 + 1 份公共规范：[统一门户](engineering/platforms/portal-platform/README.md)（接入，P0–P3）、[4 个业务平台](engineering/platforms/)（数据 V0–V3 / 模型 M0–M4 / 应用 A0–A3 / 部署 E0–E3）、[云边协同平台](engineering/platforms/vehicle-system-platform/README.md)（集成，S0–S1）、[公共规范](engineering/common/README.md)（C0–C3，含 IdP）。共 27 个阶段，当前只有设计，0 个完成。企业里对应长什么样，见[企业版参照](engineering/企业版参照.md)。

## 语言学习（[`languages/`](languages/)）

独立仓：自带 VitePress 站点与构建脚本（[languages/website/](languages/website/)），文档只引用本目录，与车辆主线无交叉，可整体拆出。

三条路线：学（6 门语言 × 126 阶段）、析（语言设计解剖）、合（Tenet 语言与 3 个编译器，2405 项测试），外加一份[计算机经典书单](languages/books/CS计算机经典书籍集.md)。

## 路线文档（[`roadmap/`](roadmap/)）

[`ph01-路线图/`](roadmap/ph01-路线图/)：车辆算法三年成长路线、技术全景、路线执行表、路线图总览；与[`ph02-AI能力/`](roadmap/ph02-AI能力/)：「从个人 AI 能力到企业底座」五篇（个人 → FDE → 企业 → 数据底座 → 一人公司）。
