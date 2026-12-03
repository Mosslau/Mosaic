# engineering —— 平台工程

> **6 个可独立部署的平台**（1 接入 + 4 业务 + 1 集成）+ **1 份公共规范**；以 [ph01 路线](../roadmap/ph01-路线图/智能电动车算法技术成长路线.md) 为唯一主线，设计先行，实现从 0 开始。
>
> 状态：**0/27 段**（6 个平台 23 段 + 公共规范 4 段，全部未开工，无代码）。

## 平台清单

| 类型 | 平台 | 做什么 | 承接域 | 承接季度 · 项目 | 段 | 状态 |
|---|---|---|---|---|---|---|
| **接入** | [统一门户](platforms/portal-platform/README.md) | 一个入口、一次登录 | —（展示层） | 全周期（无单独条目） | P0–P3 | ⬜ 0/4 |
| **业务** | [车辆数据平台](platforms/vehicle-data-platform/README.md) | 数据怎么来 | [vehicle-data](../vehicle-data/README.md) | Q1·A、Q3·C、Q4·D、Q12·L | V0–V3 | ⬜ 0/4 |
| **业务** | [车辆模型平台](platforms/vehicle-model-platform/README.md) | 模型怎么来 | [machine-learning](../machine-learning/README.md)、[deep-learning](../deep-learning/README.md)、[vehicle-algorithms](../vehicle-algorithms/README.md) | Q2·B、Q3·C、Q4·D、Q5·E、Q6·F、Q7·G、Q8·H 微调、Q10·J 评估 | M0–M4 | ⬜ 0/5 |
| **业务** | [车辆 AI 应用平台](platforms/vehicle-application-platform/README.md) | 模型怎么用 | [vehicle-ai](../vehicle-ai/README.md) | Q8·H、Q12·L | A0–A3 | ⬜ 0/4 |
| **业务** | [车端部署平台](platforms/vehicle-edge-platform/README.md) | 模型怎么上车 | [embedded-ai](../embedded-ai/README.md)、[automotive](../automotive/README.md) | Q9·I、Q10·J、Q11·K、Q12·L 车端 | E0–E3 | ⬜ 0/4 |
| **集成** | [云边协同平台](platforms/vehicle-system-platform/README.md) | 云和端怎么对话 | [projects](../projects/README.md) | Q11·K 车云通信、Q12·L | S0–S1 | ⬜ 0/2 |

> 6 个平台合计 23 段。只有「业务」那 4 个有业务能力；门户是接入平台，协同是集成平台；三者都是可独立构建、独立部署的应用。

## 公共规范

[公共规范](common/README.md)（C0–C3，4 段）不是平台，也不作为业务服务部署：

| 提供 | 内容 |
|---|---|
| C0 环境与起停 | compose、健康检查、一键清理、种子数据 |
| C1 契约与命名 | 8 个 `Ref` 的 schema、版本规则、命名规则 |
| C2 可观测与 CI | 日志/指标/trace、构建与测试流水线 |
| C3 身份基础设施 | Keycloak realm、6 个客户端、角色、服务账号、设备证书、审计 |

各平台自己实现「适配层」：token 校验、契约 SDK、健康检查、日志导出。规范只定义一次，平台各自适配，见[各平台适配清单](common/README.md)。

**不做**：业务能力、浏览器登录页、菜单、平台权限判定。

## 六个平台做什么

> 每个平台各管一段，串起来是从「车端信号」到「车上模型」的闭环；详细设计见各平台文档。

### 数据怎么流

| 平台 | 输入 → 输出 |
|---|---|
| [统一门户](platforms/portal-platform/README.md) | 浏览器 → 统一会话 + 菜单 |
| [车辆数据平台](platforms/vehicle-data-platform/README.md) | CAN/BMS/GPS/DTC → `DatasetRef` / `FeatureRef` |
| [车辆模型平台](platforms/vehicle-model-platform/README.md) | 数据/特征 → `ModelRef` / `EvalReport` / predict API |
| [车辆 AI 应用平台](platforms/vehicle-application-platform/README.md) | 文档/工单 + predict → `AnswerRef` |
| [车端部署平台](platforms/vehicle-edge-platform/README.md) | `ModelRef` → `ModelPackage` / 端侧指标 |
| [云边协同平台](platforms/vehicle-system-platform/README.md) | `ModelPackage` / `ModelRef` → `DeployRef` / 回流 |

### 逐个说

#### portal-platform（接入平台）

- **做**：微前端基座、登录/回调/会话/登出、菜单与路由、子应用注册表、系统控制台入口。
- **不做**：任何业务；不碰数据、模型、推理。
- **产物**：统一会话，五个入口 `/data` `/model` `/app` `/edge` `/system`。
- **例子**：登录一次，点「数据平台」不再输密码；换到「模型平台」也不重登。

#### vehicle-data-platform（业务平台）

- **做**：CAN/BMS/GPS/DTC 接入与解析、时序湖、窗口/对齐/重采样、特征集、数据集服务。
- **不做**：训练、推理、知识检索、端侧。
- **产物**：`DatasetRef`、`FeatureRef`（带版本、快照、血缘）。
- **例子**：一份 CAN 日志 + DBC → 标准帧表 → 行程切片 → 能耗特征集。

#### vehicle-model-platform（业务平台）

- **做**：实验可复现、训练管线、按车辆/场景/时间切分的评估、模型仓库、在线推理与监控。
- **不做**：数据接入、知识检索、端侧运行时。
- **产物**：`ModelRef`、`EvalReport`、predict API。
- **例子**：用能耗特征训 LightGBM/XGBoost，出评估报告，发布 v1 并上线 API。

#### vehicle-application-platform（业务平台）

- **做**：手册/工单/图片接入、检索与引用、生成与评测、Agent 工具调用与审批。
- **不做**：训练（调模型平台）、端侧。
- **产物**：`AnswerRef`（答案 + 证据 + 置信）。
- **例子**：问「这辆车为什么报 P0A1」→ 检索维修手册 → 调故障模型 → 输出带引用的诊断步骤。

#### vehicle-edge-platform（业务平台）

- **做**：PyTorch → ONNX → INT8、C++ 端侧运行时、延迟/内存/功耗/精度指标、包签名。
- **不做**：云端训练、湖仓。
- **产物**：`ModelPackage`（含 manifest、校验和）、`TelemetryRef`。
- **例子**：故障模型转 ONNX、量化 INT8、C++ 回放 CAN 流，延迟 12ms、内存 8MB。

#### vehicle-system-platform（集成平台）

- **做**：下发编排（批次/灰度/暂停/回滚）、车辆-模型版本账本、遥测回流、端到端联调与演练。
- **不做**：训练、推理、存原始数据（都调前四个平台）。
- **产物**：`DeployRef`、回流数据集、联调/回滚记录。
- **例子**：SOH 模型 v2 先发 10 台，记录每台跑的版本，异常时回滚到 v1。

### 它们怎么串

```text
车端信号 ──▶ 数据平台 ──▶ 模型平台 ──▶ 应用平台 ──▶ 人
                              │
                              └──▶ 部署平台 ──▶ 车端
                                        ▲            │
                                        └─ 协同平台 ◀─┘（回流/下发/回滚）

门户：所有平台的统一入口
规范（common）：所有平台共用的契约、环境、IdP、日志
```

### 怎么记

- **数据**：数据怎么来
- **模型**：模型怎么来
- **应用**：模型怎么用
- **部署**：模型怎么上车
- **协同**：云和端怎么对话
- **门户**：怎么进来

一句话：**前四个是「造、用、装」，协同是「连」，门户是「进」；common 不是平台，是它们共用的说明书和门禁配置。**

## 分层

```text
engineering/
├── README.md                              # 本文件：总图 + 范围边界
├── platforms/
│   ├── portal-platform/README.md          # 接入平台（P0–P3）
│   ├── vehicle-data-platform/README.md    # 业务平台（V0–V3）
│   ├── vehicle-model-platform/README.md   # 业务平台（M0–M4）
│   ├── vehicle-application-platform/README.md # 业务平台（A0–A3）
│   ├── vehicle-edge-platform/README.md    # 业务平台（E0–E3）
│   └── vehicle-system-platform/README.md  # 集成平台（S0–S1）
├── common/README.md                       # 公共规范（C0–C3，不是平台）
├── 企业版参照.md                           # 企业版形态对照（参照系，不进入 27 段）
```

## 路线怎么落到平台

> ph01 只写了 3 个平台名：第一年「车辆数据+算法平台」、第二年「Vehicle AI Platform」、第三年「Vehicle Edge AI / Vehicle AI System」。本目录按**工程职责**拆成 5 个业务/集成平台，另加接入平台与公共规范。

| 路线目标 | 原文 | 拆成 |
|---|---|---|
| 第一年 | 车辆数据+算法平台（第 24 行） | 数据平台 + 模型平台 |
| 第二年 | Vehicle AI Platform（第 30 行） | 模型平台（训练/微调/评估）+ 应用平台（RAG/Agent） |
| 第三年 | Vehicle Edge AI / Vehicle AI System（第 36 行） | 部署平台 + 协同平台 |
| 全周期 | 工程方向：可训练、可部署、可监控、可迭代（第 12 行） | 公共规范 |
| 全周期（展示） | 无单独条目 | 统一门户（微前端 + SSO） |

逐条原句对照见各平台文档的「承接路线」节；门户与规范不承接具体季度，只负责把平台跑起来、连起来、呈现出来。逐季度的项目与平台段同步排期见[路线执行表](../roadmap/ph01-路线图/智能电动车算法路线执行表.md)。

## 契约

平台之间只认 8 个 `Ref`，schema、版本规则由[公共规范 C1](common/README.md) 定死：

| 契约 | 生产方 | 消费方 | 关键字段 |
|---|---|---|---|
| `DatasetRef` | 数据平台 | 模型平台、应用平台 | `dataset_id`、`version`、`schema_hash`、`snapshot_hash` |
| `FeatureRef` | 数据平台 | 模型平台 | `feature_set_id`、`version`、`definition_hash` |
| `ModelRef` | 模型平台 | 应用平台、部署平台、协同平台 | `model_id`、`version`、`metrics`、`data_refs` |
| `EvalReport` | 模型平台 | 协同平台、项目验收 | `model_ref`、`slices`、`metrics`、`pass` |
| `AnswerRef` | 应用平台 | 用户、审计 | `answer`、`evidence[]`、`model_refs[]`、`policy` |
| `ModelPackage` | 部署平台 | 协同平台、车端 | `package_id`、`format`、`quant`、`sha256`、`manifest` |
| `DeployRef` | 协同平台 | 部署平台、模型平台 | `deploy_id`、`package_id`、`targets[]`、`rollback_to` |
| `TelemetryRef` | 车端 / 协同平台 | 数据平台、模型平台 | `device_id`、`package_id`、`window`、`metrics[]` |

## SSO 一览

- IdP（OIDC，默认 Keycloak）在[公共规范 C3](common/README.md)：realm `lattice`、6 个客户端（portal + 5 个平台）、角色、服务账号、设备证书、审计；
- 接入在[门户 P1](platforms/portal-platform/README.md)：登录/回调/会话/登出/401 由门户 BFF 统一处理，token 不进浏览器；
- 一次登录：门户登录后，点任一子应用不再要密码；
- 每个平台仍有自己的 `viewer / operator / admin`，API 侧二次校验；
- 车端设备用 mTLS 证书，不走 SSO。

## 范围边界（不做什么）

以下企业能力**不建**，只登记；只有 ph01 某个季度/项目明确需要、且能写成一条验收时，才升格进对应平台的段表。

| 能力 | 为什么不在 ph01 | 何时考虑 |
|---|---|---|
| 多租户 / 多区域 | 个人三年路线，单用户 | 对外提供服务时 |
| 保修反欺诈 / 合同 / 门店 | 项目 A–L 没有这些交付物 | 企业车联网项目 |
| NL→MQL | 没有 BI / 自助分析需求 | 有指标查询入口时 |
| 13 个主数据域 | 只需车辆/电池/故障码/工单 | 企业主数据治理 |
| R155 / R156 合规 | 个人路线不涉及量产认证 | 量产/出海合规 |
| HA/DR、FinOps | 单机、单用户 | 生产化、成本核算 |
| 语义本体 | 只需指标与实体，不需要本体推理 | 企业知识图谱 |
| Flink / Spark 流批 | 项目 A/C/D 离线批处理足够 | 实时数据量上来 |
| 企业知识引擎（合同/会议） | 项目 H 只需 DTC/维修知识 | 企业文档场景 |

这些能力在企业里的形态见[企业版参照](企业版参照.md)；它们只作对照，不进入 27 段。

## 文档纪律

- **主语判据**：平台 / 规范 / 业务域 → 本目录；人 / 岗位 / 成长路线 → [`roadmap/`](../roadmap/)；领域知识与练习 → 9 个域目录。
- **单一权威**：每个平台的架构、段与验收只在它自己的文档里写一次；本 README 只维护清单、边界、契约与范围。
- **状态纪律**：⬜ 未开始 / 🚧 进行中 / ✅ 已完成（必须带日期与实测证据）；未实现的绝不按「已跑通」叙述。
- **企业能力隔离**：多租户、合规、工单、主数据等只进本文「范围边界」，不计入 ph01 完成度。
- **参照与范围分离**：企业版形态只写进[企业版参照](企业版参照.md)，不写进段表、不计入完成度。

## 相关目录

| 目录 | 内容 |
|---|---|
| [roadmap/ph01-路线图/](../roadmap/ph01-路线图/) | 智能电动车算法三年路线与全景；本目录的唯一主线 |
| [projects/](../projects/README.md) | 项目 A–L 的验收物，各平台的最终落点（L 为跨平台集成，验收见[协同平台 S1](platforms/vehicle-system-platform/README.md)） |
| [企业版参照](企业版参照.md) | 6 个平台的企业形态（看得见 / 组件 / 组织）、隐形平台与非功能差距；参照系，不进入 27 段 |

## 状态

| 项 | 值 |
|---|---|
| 平台 | 6 个（接入 1 + 业务 4 + 集成 1） |
| 段 | 0/27（P4 + V4 + M5 + A4 + E4 + S2 + C4） |
| 代码 | 无 |
| 最近完成 | — |
