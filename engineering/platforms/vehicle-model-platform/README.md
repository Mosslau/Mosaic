# 车辆模型平台（Vehicle Model Platform）

> 单元 VMP · 承接 [machine-learning](../../../machine-learning/README.md)、[deep-learning](../../../deep-learning/README.md)、[vehicle-algorithms](../../../vehicle-algorithms/README.md) · 状态 **⬜ 0/5**（设计，无实现）
> 上游 [车辆数据平台](../vehicle-data-platform/README.md) ｜ 下游 [应用平台](../vehicle-application-platform/README.md)、[部署平台](../vehicle-edge-platform/README.md) ｜ 总图 [engineering](../../README.md)

## 1. 一句话与边界

一句话：把数据变成**可复现、可评估、可上线**的模型。

| 做 | 不做 |
|---|---|
| 实验可复现、训练管线 | 数据接入、清洗、存储 |
| 按车辆/场景/时间切分的评估 | 知识检索、问答、Agent |
| 模型仓库、血缘、晋级与回滚 | 端侧运行时、量化、下发 |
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
| Q10 · J | 导出前的「模型评估」 | M2、M3 |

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
                          推理服务（REST / 批）──▶ 监控（延迟 / 漂移 / 精度）
```

## 4. 契约

| 方向 | 契约 | 说明 |
|---|---|---|
| 输入 | `DatasetRef`、`FeatureRef` | 只通过数据平台 API 拉取，不直连存储 |
| 输出 | `ModelRef`、`EvalReport` | 模型版本与评估报告；`ModelRef` 带数据/代码/配置三元组 |
| 对外 | predict API | 应用平台（`svc-vap`）、协同系统调用 |

## 5. 阶段与验收

| 段 | 能力 | 验收 | 挂项目 |
|---|---|---|---|
| **M0** | 实验可复现 | M0-1 一条命令复现一次实验（同数据/配置/种子）· M0-2 数据/代码/配置三元组有记录 · M0-3 运行环境锁定 | B |
| **M1** | 训练管线 | M1-1 YAML 配置化训练 · M1-2 checkpoint 保存与断点恢复 · M1-3 sklearn 与 PyTorch 两类模型统一入口 | B、C、D、E、F、G |
| **M2** | 评估与对比 | M2-1 按车辆/场景/时间切分且不泄漏 · M2-2 生成 `EvalReport` · M2-3 基线 vs 候选对比 | C、D、F、G、J |
| **M3** | 模型仓库 | M3-1 `ModelRef` 可追溯到数据与代码 · M3-2 晋级/回滚（dev → staging → prod）· M3-3 与 `DatasetRef` / `FeatureRef` 绑定 | D、G、H |
| **M4** | 推理与监控 | M4-1 在线 API + 批推理 · M4-2 延迟/错误率/漂移指标 · M4-3 漂移告警与回滚 | C、D、H、J |

## 6. 接入门户

| 项 | 值 |
|---|---|
| 门户路由 | `/model/*` |
| 子应用 | 独立构建，注册到门户的 `apps.json` |
| 登录 / 登出 | 由[门户 P1](../portal-platform/README.md) 统一处理；本平台不实现登录页 |
| `client_id` / 角色 | `vmp` / `model-viewer`、`model-trainer`、`model-admin`（配置见[公共规范 C3](../../common/README.md)） |
| 服务账号 | `svc-vap`（`model:predict`）、`svc-vep`（`model:read`）、`svc-vsys`（`model:read`） |

**依赖与适配（公共规范）**：

| 依赖 | 本平台实现 |
|---|---|
| token 校验 | `aud=vmp`、`exp`、`model-*` 角色 |
| 契约 SDK | `ModelRef` / `EvalReport` 读写与版本校验 |
| 训练归属 | 训练任务按 `sub` 记录 |
| 日志 / trace | OTel 导出，复用规范的 trace 格式 |

> API 侧仍校验 `aud` 与角色；训练任务按 `sub` 记归属；token 不下发到浏览器。

## 7. 与相邻平台

- **数据平台**：拉 `DatasetRef` / `FeatureRef`（`svc-vmp`），不直连对象存储。
- **应用平台**：提供 predict API；应用平台不训练。
- **部署平台**：按 `ModelRef` 拉模型，做转换/量化。
- **协同系统**：发布 `ModelRef` 进入下发流程，`DeployRef` 回写发布状态。

## 8. 选型与自研边界

| 层 | 集成 | 自研 |
|---|---|---|
| 实验/仓库 | MLflow（tracking + registry） | 三元组约定、模型卡 |
| 训练 | scikit-learn、PyTorch、XGBoost / LightGBM | 任务模板、切分器 |
| 服务 | FastAPI、ONNX 导出（交给部署平台） | 批/流封装、灰度 |
| 监控 | Prometheus、Evidently（漂移） | 业务指标与告警规则 |

### 企业版参照

- **看得见**：实验对比、Notebook、流水线 DAG、模型卡、上线审批、监控大盘。
- **组件**：实验追踪（MLflow / W&B）、流水线（Kubeflow / Argo）、训练调度（K8s + Volcano / Ray）、特征平台（Feast）、模型仓库（MLflow Registry / Harbor）、推理（KServe / Triton）、监控（Evidently / Prometheus）。
- **组织**：算法团队提需求；平台团队供 GPU 配额、环境与发布通道；模型治理决定谁能上线、如何回滚。
- **依赖的隐形平台**：调度中心、可观测、FinOps（GPU 成本）。
- **与本文最小版的差异**：多出特征平台、GPU 多租户、配额计费、模型审批与合规。

完整对照（隐形平台、非功能、27 段映射）见[企业版参照](../../企业版参照.md)。

## 9. 状态

| 项 | 值 |
|---|---|
| 段 | ⬜ 0/5 |
| 代码 | 无 |
| 下一步 | M0 + M1：拿项目 B 的驾驶行为数据跑通一次可复现训练 |
