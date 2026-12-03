# 云边协同平台（Vehicle AI System）

> 平台 VSys · **集成平台** · 承接 [projects](../../../projects/README.md) / 项目 L · ph01 原名 **Vehicle AI System** · 状态 **⬜ 0/2**（设计，无实现）
> 上游 [部署平台](../vehicle-edge-platform/README.md)、[模型平台](../vehicle-model-platform/README.md)、[应用平台](../vehicle-application-platform/README.md)、[数据平台](../vehicle-data-platform/README.md) ｜ 下游 车端 ｜ 总图 [engineering](../../README.md)

## 1. 一句话与边界

一句话：**云和端怎么对话**——模型怎么下去、结果怎么回来、版本怎么对得上。

| 做 | 不做 |
|---|---|
| 下发编排（批次、灰度、暂停、回滚） | 训练模型（模型平台） |
| 车辆-模型版本账本 | 推理（部署平台 / 车端） |
| 数据回流管道（遥测、异常、日志） | 存原始数据（数据平台） |
| 端到端联调（项目 L）与故障演练 | 新业务能力 |

## 2. 承接路线

| 季度 · 项目 | 路线原句（节选） | 本系统接哪一段 |
|---|---|---|
| Q11 · K | 「数据上传、车云通信」 | 回流管道 |
| Q12 · L | 「Vehicle AI System Architecture、Cloud-edge computing、Vehicle AI data loop、Model lifecycle、Model deployment、Model versioning、AI monitoring、Data drift、OTA 模型更新概念、车端模型安全与验证、系统级测试、故障回退」；「车辆数据反馈、模型版本管理、云端分析、模型更新流程原型、AI 结果监控、车端与云端模型协同」 | S0–S1 全部 |

> 项目 L 的「云端」归数据/模型/应用平台，「车端」归部署平台；本系统只负责把两边**接起来**。

## 3. 架构

```text
模型平台 ──ModelRef──▶ 部署平台 ──ModelPackage──┐
                                                  ▼
                                        下发编排（批次/灰度/回滚）
                                                  │ DeployRef
                                                  ▼
                                                车端
                                                  │ TelemetryRef
                                                  ▼
                                        回流管道（遥测/异常/日志）
                                                  │
                        ┌─────────────────────────┼───────────────────────┐
                        ▼                         ▼                       ▼
                   数据平台（原始/特征）      模型平台（漂移/再训练）    应用平台（诊断）
```

版本账本记录：`vehicle_id`、`package_id`、`model_ref`、`version`、`deployed_at`、`status`、`rollback_to`。

## 4. 契约

| 方向 | 契约 | 说明 |
|---|---|---|
| 输入 | `ModelPackage`（部署平台）、`ModelRef`（模型平台） | 只发已评估、已签名的包 |
| 输出 | `DeployRef` | 记录目标批次、状态、回滚版本 |
| 输入 | `TelemetryRef`（车端） | 端侧指标、异常、日志摘要 |
| 输出 | 回流数据集/事件 | 给数据平台与模型平台 |

## 5. 阶段与验收

| 段 | 能力 | 验收 | 挂项目 |
|---|---|---|---|
| **S0** | 契约与账本 | S0-1 `DeployRef` / `TelemetryRef` 冻结 · S0-2 账本能回答「这辆车现在跑哪个模型、什么时候发的」 · S0-3 断网/离线/版本不兼容的降级策略有文档且可模拟 | K |
| **S1** | 端到端与演练 | S1-1 项目 L 链路跑通（信号 → 端侧推理 → 云端回流 → 再训练）· S1-2 灰度发布与回滚演练各一次 · S1-3 故障回退演练（旧版本可用） | L |

## 6. 接入门户与控制台

| 项 | 值 |
|---|---|
| 门户路由 | `/system/*`（系统控制台） |
| 控制台 | 门户的子应用，展示下发/版本/健康并触发回滚；实现在[门户 P3](../portal-platform/README.md) |
| 登录 / 登出 | 由[门户 P1](../portal-platform/README.md) 统一处理；本平台不实现登录页 |
| `client_id` / 角色 | `vsys` / `sys-operator`、`sys-admin`（配置见[公共规范 C3](../../common/README.md)） |
| 服务账号 | `svc-vsys`（`package:read`、`deploy:write`、`model:read`） |
| 设备身份 | 车端 mTLS + 包验签；**设备不走 SSO** |

**依赖与适配（公共规范）**：

| 依赖 | 本平台实现 |
|---|---|
| token 校验 | `aud=vsys`、`exp`、`sys-*` 角色 |
| 契约 SDK | `DeployRef` / `TelemetryRef` 读写与版本校验 |
| 高风险动作 | 双人审批（`sys-operator` 发起 + `edge-admin` 审批） |
| 设备与包 | 设备证书校验、包签名验签 |

> 下发是高风险动作：`sys-operator` 发起 + `edge-admin` 审批（双人），审批记录进审计。

## 7. 与相邻平台

- **模型平台**：读 `ModelRef` 与 `EvalReport`，确认包来自已评估版本。
- **部署平台**：读 `ModelPackage`，不自己打包。
- **数据平台**：把 `TelemetryRef` 落成回流数据。
- **应用平台**：把诊断结论关联到车辆/版本（后续）。

## 8. 选型与自研边界

| 层 | 集成 | 自研 |
|---|---|---|
| 账本 | Postgres | 版本状态机、审计字段 |
| 编排 | 简单 worker / 队列 | 批次、灰度、暂停、回滚 |
| 传输 | HTTPS / MQTT（按车端能力） | manifest 拉取与验签 |
| 演练 | 脚本 + 回放 | 断网/降级/回滚剧本 |

### 企业版参照

- **看得见**：车队地图、版本分布、告警、下发编排、回流数据看板、演练记录。
- **组件**：版本账本、下发编排、遥测管道（MQTT / Kafka）、数据闭环、A/B、告警；对接国标（如 GB/T 32960）与数据出境合规。
- **组织**：车联网团队 + 数据 / 算法团队 + 法规合规。
- **依赖的隐形平台**：消息（MQTT / Kafka）、可观测、IAM。
- **与本文最小版的差异**：多出车队管理、法规上报、数据出境、SLA。

完整对照（隐形平台、非功能、27 段映射）见[企业版参照](../../企业版参照.md)。

## 9. 状态

| 项 | 值 |
|---|---|
| 段 | ⬜ 0/2 |
| 代码 | 无 |
| 下一步 | S0：先定 `DeployRef` / `TelemetryRef` 与账本，拿项目 K 的车云通信做一次模拟下发 |
