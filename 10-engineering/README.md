# 10-engineering —— 工程系统

> Mosaic 第 ③ 部分的两个并列平台：[AI 平台](ai-platform.md)（模型与智能侧）与[数据平台](data-platform.md)（数据供给侧）。两者都以「成熟开源集成 + 薄自研胶水」构建，按**能力域 D 阶段**推进：一个阶段建一个能力域，阶段结束必须有一条端到端证明。
>
> 每篇 = 平台设计 + 建设状态 + 业务域诉求/增量；职业路线在 [roadmap/ph02-AI能力](../roadmap/ph02-AI能力/)。

## 两个平台

| 平台 | 定位 | 阶段 | 验收编号 | 完成度 | 篇幅 |
|---|---|---|---|---|---|
| [AI 平台](ai-platform.md) | 数据 + 算力 + 模型 + 应用共栈 | D0–D10（11 段） | `A0-1` … `A10-9` | 0/11 | 约 320 行 |
| [数据平台](data-platform.md) | 湖仓为真相源 + 控制面 + 语义层 | D0–D12（13 段） | `V0-1` … `V12-6` | 0/13 | 约 470 行 |

> 验收编号按阶段重新编：`A<阶段>-<序号>` / `V<阶段>-<序号>`；不再使用旧的 A1–A62 / V1–V48。

## 当前状态

- **两个平台都只有设计，没有实现代码**：24 个 D 阶段全部未开始（0/24）。
- 原 `agent-platform`（运行时/教程/前端）、`compose/` D0 底座与数据平台 P1/P2 demo 已移出仓库，实测记录见 git 历史。
- 下一步：AI 平台与数据平台都从 D1 开始——先冻结契约（AI：`AssetRef`/`Answer`/`Service`/`Ledger`；数据：`EntityRef`/`MetricRef`/`EvidenceRef`/`Policy`），再进各自 D2 纵切。
- 每个阶段必须有「命令 + 输入 + 观察结果」三要素证据；**文档写完不等于完成**。

## 共享与分工

| 共享物 | 归属 | 使用方 |
|---|---|---|
| K8s 集群 | AI 平台（D6） | 两平台共用、队列分开 |
| 对象存储（RustFS/云 S3·OSS）+ Iceberg 湖（含 Polaris REST Catalog） | 数据平台（D2/D3） | AI 平台 D4 |
| Vault / 可观测 | AI 平台 D0/D8 | 两平台共用 |
| 模型网关 / MCP / 沙箱 | AI 平台 D8 | 数据平台 D10 调用 |
| 数据任务调度（DolphinScheduler） | 数据平台 D5 | — |
| 模型/集成任务调度（Airflow） | AI 平台 D9 | — |

## 跨平台契约（数据 ↔ AI）

| 契约 | 方向 | 关键字段 | 规则 |
|---|---|---|---|
| `EntityRef` | 数据 → AI | `entity_type`、`entity_id`、`version`、`source`、`policy` | 文档中的设备/合同/工单必须能挂到实体；无实体不编造 |
| `MetricRef` | 数据 → AI | `metric_id`、`definition_version`、`snapshot`、`dimensions` | 指标必须引用已发布 `metric_def`；禁止 AI 自造口径 |
| `EvidenceRef` | 双向 | `source_type`、`locator`、`snapshot`、`hash`、`policy` | 任何事实性结论必须带证据；证据可回到原表/原文/原片段 |
| `Policy` | 共享 | `subject`、`resource`、`action`、`tenant`、`purpose` | 检索与回答都校验；默认拒绝，越权内容不返回 |

**四条硬规则**：① 涉及结构化事实的 AI 回答至少带一个 `EntityRef` 或 `MetricRef`；② 事实性结论必须带 `EvidenceRef`，没有证据只能标「推测」；③ 检索、生成、建议动作都必须过 `Policy`；④ 两条线共用同一套评测（实体链接、口径、引用、越权）。

## 文档纪律

- **主语判据**：平台 / 系统 / 业务域 → 本目录；人 / 岗位 / 成长路线 → `roadmap/`。
- **单一权威**：架构、选型、D 阶段与验收只在平台长文里写一次；索引页只维护状态与导航。
- **状态纪律**：⬜ 未开始 / 🚧 进行中 / ✅ 已完成（必须带日期与实测证据）；未实现的不按「已跑通」叙述。

## 相关目录

| 目录 | 内容 |
|---|---|
| [roadmap/ph02-AI能力/](../roadmap/ph02-AI能力/) | 个人能力 → FDE → 企业 → 数据底座 → 一人公司五篇；平台方向的职业路线 |
| [roadmap/ph01-路线图/](../roadmap/ph01-路线图/) | 智能电动车算法三年路线与全景（本目录两篇「下篇」服务的项目来源） |
