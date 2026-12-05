# 数据中台

> 单元 VDP · 承接 [vehicle-data](../../vehicle-data/README.md) · 状态 **⬜ 0/4**（设计，无实现）
> 上游 [公共规范](../common/README.md) ｜ 下游 [算法中台](../vehicle-algorithm-platform/README.md)、[AI 应用平台](../ai-application-platform/README.md) ｜ 总图 [engineering](../README.md)

## 1. 职责与边界

一句话：把车上的原始信号变成**可训练、可追溯**的数据。

| 做 | 不做 |
|---|---|
| CAN / BMS / GPS / DTC 接入与解析 | 模型训练、推理 |
| 时序湖、窗口、对齐、重采样 | 知识检索、Agent |
| 特征集、数据集版本与快照 | 端侧运行时、下发 |
| 数据集/特征 API + 权限与审计 | 业务语义、工单闭环 |

## 2. 承接路线

| 季度 · 项目 | 路线原句（节选） | 本平台接哪一段 |
|---|---|---|
| Q1 · A | 「CAN、BMS、GPS、DTC」「时间窗口、采样、时间对齐」；「车辆数据清洗、时间戳对齐、异常数据过滤、车辆行程识别、行程数据切片、统计特征提取、信号可视化」 | V0 样例、V1 接入、V2 时序湖 |
| Q3 · C | 能耗特征；「Baseline 模型、LightGBM 模型、XGBoost 模型、模型评价、预测 API」的输入 | V3 特征集 |
| Q4 · D | 「车辆故障数据集、DTC 数据分析、故障前信号特征」 | V2 / V3 故障数据集 |
| Q12 · L | 「车辆数据平台、车辆数据服务」 | 全部段 |

## 3. 架构

```text
CAN 日志 / DBC ─┐
BMS 数据        ├─▶ 接入层（解析 / 校验 / 幂等）─▶ 原始层（不可变对象存储）
GPS 轨迹        │                                        │
DTC 快照 ───────┘                                        ▼
                                                  时序层（Parquet 分区 + 快照）
                                                         │
                                                         ▼
                                                  特征层（FeatureRef）
                                                         │
                                                         ▼
                                                  服务层（API + SSO + 审计）
```

## 4. 输入与输出

| 方向 | 契约 | 说明 |
|---|---|---|
| 输入 | 原始日志、TSP 回流、诊断和复核记录 | CAN、BMS、GPS、DTC 等信号及关联标签 |
| 输入 | 样本、标签与特征口径 | 算法中台定义，数据中台保留规则版本和原始来源 |
| 输出 | `DatasetRef`、`FeatureRef` | 字段与版本规则见[公共规范 C1](../common/README.md) |
| 不生产 | `ModelRef`、`AnswerRef` | 训练在算法中台，回答在 AI 应用平台 |

## 5. 阶段与验收

| 段 | 能力 | 验收 | 挂项目 |
|---|---|---|---|
| **V0** | 样例与起停 | V0-1 一条命令起（复用 C0）· V0-2 CAN/BMS/GPS/DTC 各一份样例可查 · V0-3 信号数据字典（单位/频率/范围） | A |
| **V1** | 信号接入 | V1-1 一份 CAN 日志 + DBC → 标准帧表 · V1-2 同一日志重放两次结果一致 · V1-3 DTC 与行程关联 | A |
| **V2** | 时序湖 | V2-1 行程切片（点火 → 熄火）· V2-2 窗口/对齐/重采样可复现 · V2-3 删库后能从原始层重建 | A、C、D |
| **V3** | 特征与数据服务 | V3-1 能耗特征集 · V3-2 以带来源的标签生成故障数据集（含故障前窗口与数据集版本）· V3-3 `DatasetRef` / `FeatureRef` API + SSO + 审计 | C、D、L |

## 6. 接入门户

| 项 | 值 |
|---|---|
| 门户路由 | `/data/*` |
| 子应用 | 独立构建，注册到门户的 `apps.json` |
| 登录 / 登出 | 由[门户 P1](../unified-portal/README.md) 统一处理；本平台不实现登录页 |
| `client_id` / 角色 | `vdp` / `data-viewer`、`data-operator`、`data-admin`（配置见[公共规范 C3](../common/README.md)） |
| 服务账号 | `svc-vmp`（`dataset:read`、`feature:read`）、`svc-vap`（`feature:read`） |

**依赖与适配（公共规范）**：

| 依赖 | 本平台实现 |
|---|---|
| token 校验 | `aud=vdp`、`exp`、`data-*` 角色 |
| 契约 SDK | `DatasetRef` / `FeatureRef` 读写与版本校验 |
| 健康检查 | `/healthz` |
| 日志 / trace | OTel 导出，复用规范的 trace 格式 |

> API 侧仍校验 `aud` 与角色（纵深防御）；token 不下发到浏览器。

## 7. 与相邻平台

- **TSP**：接收设备上报消息并转发回流事件；数据中台负责接入校验、信号标准化、存储和治理。
- **算法中台**：提供数据与特征 API，按其样本、标签和特征口径加工与版本化。

- **应用平台**：只读特征/指标；不写。
- **协同系统**：接收 `TelemetryRef` 回流，落回时序层（后续段）。

## 8. 选型与自研边界

| 层 | 集成 | 自研 |
|---|---|---|
| 存储 | MinIO / 云对象存储 | 分区与快照约定 |
| 计算 | DuckDB、Parquet | DBC 解析适配、行程切片、特征定义 |
| 服务 | FastAPI、Pydantic | 契约校验、权限与审计 |
| 版本 | 可选 Iceberg 快照 | `DatasetRef` / `FeatureRef` 版本规则 |

不引入 Kafka / Flink：ph01 的项目 A/C/D 都是离线批处理；需要实时化时再评估。

### 企业版参照

- **看得见**：数据地图 / 资产目录、SQL 开发 IDE、调度 DAG、质量看板、权限申请、血缘图。
- **组件**：采集（Kafka / Flink CDC / DataX）→ 湖仓（S3/OSS + Iceberg/Hudi）→ 计算（Spark / Flink / Trino / ClickHouse / Doris）→ 调度（Airflow）→ 元数据（DataHub / Atlas）→ 质量（Great Expectations）→ 权限（Ranger）。
- **组织**：数据平台团队 + 数据治理委员会，按域设数据 owner / steward。
- **依赖的隐形平台**：调度中心、元数据与治理、权限、可观测、FinOps。
- **与本文最小版的差异**：多出采集、调度、治理、权限、成本五块；规模从 GB 到 PB。

完整对照（隐形平台、非功能、27 段映射）见[企业版参照](../企业版参照.md)。

## 9. 状态

| 项 | 值 |
|---|---|
| 段 | ⬜ 0/4 |
| 代码 | 无 |
| 下一步 | V0 样例数据 + V1 一份 CAN 日志跑通 |
