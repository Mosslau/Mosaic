# 算法中台

> 单元 VMP · 承接 [machine-learning](../../machine-learning/README.md)、[deep-learning](../../deep-learning/README.md)、[vehicle-algorithms](../../vehicle-algorithms/README.md) · 状态 **⬜ 0/6**（设计，无实现）
> 上游 [数据中台](../vehicle-data-platform/README.md) ｜ 下游 [AI 应用平台](../ai-application-platform/README.md)、[车联网中台（TSP）](../vehicle-telematics-platform/README.md) ｜ 总图 [engineering](../README.md)

## 1. 职责与边界

一句话：把数据变成**可复现、可评估、可上线**的模型。

| 做 | 不做 |
|---|---|
| 实验可复现、训练管线 | 数据接入、清洗、存储 |
| 按车辆/场景/时间切分的评估 | 知识检索、问答、Agent |
| 模型仓库、血缘、版本晋级与发布审批 | 端侧运行与车队下发 |
| 定义样本口径、标签规则与特征规格 | 数据集与标签生产 |
| 转换量化、目标硬件验证、制包与签名 | OTA 任务与车端激活 |
| 在线推理与监控（延迟/漂移/精度） | 业务动作（工单、派单） |

## 2. 承接路线

| 季度 · 项目 | 路线原句（节选） | 本平台接哪一段 |
|---|---|---|
| Q2 · B | 回归/分类/聚类/异常检测；「模型开发、评估、调优」 | M0、M1、M2 |
| Q3 · C | 「Baseline 模型、LightGBM、XGBoost、模型评价、预测 API」 | M1、M2、M4 |
| Q4 · D | 「ML Pipeline、模型版本管理、实验管理、模型训练流程、模型评估流程、Model Serving、Docker、FastAPI、模型监控、数据漂移」 | M0–M4 |
| Q5 · E | 「训练模型、模型评价、模型保存、推理服务」 | M1、M2、M4 |
| Q6 · F | 多变量时序异常；Recall / F1 / PR-AUC / 检测延迟 | M1、M2 |
| Q7 · G | 电池健康与异常模型；公开数据集训练与验证 | M1、M2、M3 |
| Q8 · H | 「Fine-tuning、MLOps、Evaluation」（模型侧） | M1、M2、M3 |
| Q10 · J | 模型评估、ONNX 导出、INT8 量化与硬件验证 | M2、M3、E0（复用车端 E2 指标） |

> 「Fine-tuning」在 ph01 里是 Vehicle AI Platform 的一部分；本平台只接**模型侧**（训练/微调/评估/仓库），知识与 Agent 在应用平台。LLM 微调是 M1 的一个任务类型，不是默认路径。

## 3. 架构

```text
DatasetRef / FeatureRef ─▶ 实验环境（配置 / 种子 / 数据版本）
                                │
                                ▼
                          训练管线（sklearn / PyTorch，CPU / GPU）
                                │
                                ▼
                          评估（按车辆 / 场景 / 时间切分）──▶ EvalReport
                                │
                                ▼
                          模型仓库（ModelRef，血缘 / stage / 回滚）
                                │
                                ▼
                   ┌────────────┴────────────┐
                   ▼                         ▼
          云端推理（REST / 批）       转换量化 → 硬件验证 → 签名制包
                   │                         │
                   ▼                         ▼
          运行与效果监控             发布审批 → ModelPackage → TSP
```

## 4. 输入与输出

| 方向 | 契约 | 说明 |
|---|---|---|
| 输入 | `DatasetRef`、`FeatureRef` | 只通过数据中台 API 拉取，不直连存储 |
| 输出 | `ModelRef`、`EvalReport` | 模型版本与评估报告；`ModelRef` 带数据/代码/配置三元组 |
| 输入 | `DeployRef`、`TelemetryRef` | 按发布批次、实际运行包和时间关联端侧运行数据与后续标签 |
| 输出 | `ModelPackage` | 算法中台签名并批准的包交由 TSP 分发，包记录模型版本、输入输出规格和硬件约束 |
| 对外 | predict API | AI 应用平台（`svc-vap`）调用 |

## 5. 阶段与验收

| 段 | 能力 | 验收 | 挂项目 |
|---|---|---|---|
| **M0** | 实验可复现 | M0-1 一条命令复现一次实验（同数据/配置/种子）· M0-2 数据/代码/配置三元组有记录 · M0-3 运行环境锁定 | B |
| **M1** | 训练管线 | M1-1 YAML 配置化训练 · M1-2 checkpoint 保存与断点恢复 · M1-3 sklearn 与 PyTorch 两类模型统一入口 | B、C、D、E、F、G |
| **M2** | 评估与对比 | M2-1 按车辆/场景/时间切分且不泄漏 · M2-2 生成 `EvalReport` · M2-3 基线 vs 候选对比 | C、D、F、G、J |
| **M3** | 模型仓库 | M3-1 `ModelRef` 可追溯到数据与代码 · M3-2 晋级/回滚（dev → staging → prod）· M3-3 与 `DatasetRef` / `FeatureRef` 绑定 | D、G、H |
| **M4** | 推理与监控 | M4-1 在线 API + 批推理 · M4-2 延迟/错误率/漂移指标 · M4-3 漂移告警与云端服务回滚，端侧回滚经 TSP 编排 | C、D、H、J |
| **E0** | 转换、验证与制包 | E0-1 ONNX 与源模型输出在阈值内 · E0-2 目标硬件上 INT8 精度下降 ≤ 1 个百分点，延迟和资源占用满足预算 · E0-3 包带清单、校验和与签名，校验通过后完成发布审批 | J |

## 6. 接入门户

| 项 | 值 |
|---|---|
| 门户路由 | `/model/*` |
| 子应用 | 独立构建，注册到门户的 `apps.json` |
| 登录 / 登出 | 由[门户 P1](../unified-portal/README.md) 统一处理；本平台不实现登录页 |
| `client_id` / 角色 | `vmp` / `model-viewer`、`model-trainer`、`model-admin`（配置见[公共规范 C3](../common/README.md)） |
| 服务账号 | `svc-vap`（`model:predict`）、`svc-vsys`（`model:read`、`package:read`） |

**依赖与适配（公共规范）**：

| 依赖 | 本平台实现 |
|---|---|
| token 校验 | `aud=vmp`、`exp`、`model-*` 角色 |
| 契约 SDK | `ModelRef` / `EvalReport` / `ModelPackage` 读写与版本校验 |
| 训练与发布审计 | 训练按 `sub` 记录，`model-admin` 审批模型包并留审计记录 |
| 日志 / trace | OTel 导出，复用规范的 trace 格式 |

> API 侧仍校验 `aud` 与角色；训练任务按 `sub` 记归属；token 不下发到浏览器。

## 7. 与相邻平台

- **数据中台**：拉 `DatasetRef` / `FeatureRef`（`svc-vmp`），不直连对象存储。
- **AI 应用平台**：提供 predict API 与可追溯的模型版本。
- **车端运行平台**：复用 E2 的硬件与运行时测试结果，冻结包的输入输出与兼容性要求。
- **TSP**：读取已批准的模型包与评估结果，返回部署状态和遥测。TSP 负责车队灰度与回滚。

## 8. 选型与自研边界

| 层 | 集成 | 自研 |
|---|---|---|
| 实验/仓库 | MLflow（tracking + registry） | 三元组约定、模型卡 |
| 训练 | scikit-learn、PyTorch、XGBoost / LightGBM | 任务模板、切分器 |
| 云端服务 | FastAPI | 在线与批推理、云端服务灰度 |
| 转换与制包 | ONNX 导出、ONNX Runtime 量化工具，按目标硬件选 TensorRT / LiteRT | 输出对齐、精度回归、包清单与签名 |
| 监控 | Prometheus、Evidently（漂移） | 业务指标与告警规则 |

### 企业版参照

- **看得见**：实验对比、Notebook、流水线 DAG、模型卡、上线审批、监控大盘。
- **组件**：实验追踪（MLflow / W&B）、流水线（Kubeflow / Argo）、训练调度（K8s + Volcano / Ray）、特征平台（Feast）、模型仓库（MLflow Registry / Harbor）、推理（KServe / Triton）、监控（Evidently / Prometheus）。
- **组织**：算法团队提需求；平台团队供 GPU 配额、环境与发布通道；模型治理决定谁能上线、如何回滚。
- **依赖的隐形平台**：调度中心、可观测、FinOps（GPU 成本）。
- **与本文最小版的差异**：多出特征平台、GPU 多租户、配额计费、模型审批与合规。

完整对照（隐形平台、非功能、27 段映射）见[企业版参照](../企业版参照.md)。

## 9. 状态

| 项 | 值 |
|---|---|
| 段 | ⬜ 0/6 |
| 代码 | 无 |
| 下一步 | M0 + M1：拿项目 B 的驾驶行为数据跑通一次可复现训练 |
