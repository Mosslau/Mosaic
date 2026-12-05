# 公共规范（Platform Common）

> 统一门户、两个业务平台和三个中台共享的工程规范 · 状态 **⬜ 0/4**（设计）
> 上级 [平台工程](../README.md) ｜ 使用者 [门户](../unified-portal/README.md)、[车端运行平台](../vehicle-runtime-platform/README.md)、[TSP](../vehicle-telematics-platform/README.md)、[数据中台](../vehicle-data-platform/README.md)、[算法中台](../vehicle-algorithm-platform/README.md)、[AI 应用平台](../ai-application-platform/README.md)

## 1. 一句话与边界

一句话：统一起停命令、数据契约、链路追踪和身份配置。

| 做 | 不做 |
|---|---|
| 环境与起停（C0） | 任何业务能力 |
| 契约与命名（C1） | 浏览器登录页、菜单、会话（在[门户 P1](../unified-portal/README.md)） |
| 可观测与 CI（C2） | 业务指标看板 |
| 身份基础设施（C3）：IdP、客户端、角色、服务账号、设备证书、审计 | 代替平台做权限判定 |

## 2. 交付形式

它不作为独立业务服务部署，只提供三样东西：**规范**（schema、角色、trace 格式）、**脚本**（compose、CI）、**配置**（Keycloak realm 与客户端）。各平台与中台各自实现适配层，但 schema、角色、环境只有一份，避免 6 份副本漂移。

## 3. 段与验收

| 段 | 能力 | 验收 | 状态 |
|---|---|---|---|
| **C0** 环境与起停 | compose 一键起 IdP、Postgres、MinIO、portal 与 5 个服务；健康检查；一键清理；种子数据可重建 | C0-1 一条命令起全部且健康检查全绿 · C0-2 一键清理后能重建 · C0-3 密钥/环境变量不入库 | ⬜ |
| **C1** 契约与命名 | 8 项跨平台契约的 schema、版本规则、命名规则与 CI 校验 | C1-1 schema 冻结 · C1-2 兼容规则可判定（新增字段不破坏） · C1-3 CI 跑通契约校验 | ⬜ |
| **C2** 可观测与 CI | 日志/指标/trace 统一；构建与测试流水线 | C2-1 `trace_id` 贯穿 portal → 平台 → 平台 · C2-2 日志/指标看板可用 · C2-3 CI 跑通单测与契约检查 | ⬜ |
| **C3** 身份基础设施 | Keycloak realm、6 个客户端、角色模型、服务账号、设备证书、审计 | C3-1…C3-6（见 4.6） | ⬜ |

## 4. 身份基础设施（C3）

### 4.1 选型与 realm

- **IdP**：Keycloak（OIDC / OAuth2），realm `lattice`；备选 Dex / Authentik，**契约不变**，只换实现。
- **本地端口**：auth `8080`、portal `8081`、数据 `8082`、算法 `8083`、应用 `8084`、车端运行控制台 `8085`、TSP `8086`；生产按子域配置 `redirect_uri` 白名单。
- **token 策略**：access 15 分钟、refresh 8 小时滑动；签名算法与密钥轮换由 IdP 管理。

### 4.2 客户端与角色

| client_id | 平台 | redirect_uri | 角色 | 受保护资源 |
|---|---|---|---|---|
| `portal` | 统一门户 | `/auth/callback` | —（只读入口） | 平台入口、菜单 |
| `vdp` | 数据中台 | `/auth/callback` | `data-viewer` / `data-operator` / `data-admin` | 数据集、特征、管理接口 |
| `vmp` | 算法中台 | `/auth/callback` | `model-viewer` / `model-trainer` / `model-admin` | 训练、评估、仓库、推理、模型包和发布审批 |
| `vap` | AI 应用平台 | `/auth/callback` | `app-user` / `app-operator` / `app-admin` | 问答、Agent、审计 |
| `vep` | 车端运行平台 | `/auth/callback` | `edge-operator` / `edge-admin` | 车端运行控制台、运行指标 |
| `vsys` | 车联网中台（TSP） | `/auth/callback` | `sys-operator` / `sys-admin` | 设备、车辆、指令、下发、账本、演练 |

角色规则：`viewer` 只读；`operator` 可执行本平台的写操作；`admin` 管配置与权限。**管理接口只认 admin**，其余角色返回 403，匿名返回 401。

### 4.3 服务账号

| 账号 | 调用方 | 被调方 | scope |
|---|---|---|---|
| `svc-vmp` | 算法中台 | 数据中台 | `dataset:read`、`feature:read` |
| `svc-vap` | AI 应用平台 | 算法中台、数据中台 | 算法中台授予 `model:predict`；数据中台授予 `vehicle-results:read`，按授权读取车端结果 |
| `svc-vsys` | TSP | 算法中台、数据中台 | 算法中台授予 `package:read`、`model:read`；数据中台授予 `telemetry:write` |

用 client credentials，密钥轮换；需要用户上下文的审计场景再做 token exchange（RFC 8693），MVP 不做。

### 4.4 设备身份

车端设备**不走 SSO**：注册时发设备证书 + 一次性注册码，之后 mTLS；`device_id` 写入 `TelemetryRef`；证书可吊销。下发包必须签名，设备验签后才安装。

### 4.5 审计与安全基线

- **审计**：IdP 事件（登录/登出/失败/令牌刷新/管理操作）+ 平台访问日志；统一字段 `who(sub)`、`when`、`platform`、`action`、`resource`、`result`、`trace_id`。
- **基线**：PKCE S256、`state`/`nonce`、HttpOnly + SameSite=Lax + Secure、CSRF token、CORS 白名单、token 不落浏览器存储、生产强制 HTTPS、登录限流与锁定、最小权限、密钥不入库。

### 4.6 验收（IdP 侧）

| 编号 | 验收 |
|---|---|
| C3-1 | realm `lattice` 下 6 个客户端注册齐全，`redirect_uri` 白名单按环境配置 |
| C3-2 | 5 个子应用按各自角色配置授权，token 带 `roles` claim |
| C3-3 | 3 个服务账号能换取限定 scope 的 token，越权 scope 被拒 |
| C3-4 | 设备证书注册与吊销可演练，mTLS 握手成功 |
| C3-5 | 登录、登出、失败、越权事件进审计，字段齐全 |
| C3-6 | token 生命周期（15 分钟 / 8 小时）与密钥轮换可配置并生效 |

> 浏览器登录流、会话、token 注入、登出广播与 401 回跳在[门户 P1](../unified-portal/README.md)；本段只提供 IdP 与配置。

## 5. 契约（C1）

下表定义 8 项跨平台契约；字段名 snake_case，版本 semver，新增字段升 minor、破坏性变更升 major，保留一个 minor 兼容窗口。

| 契约 | 生产方 | 消费方 | 关键字段 |
|---|---|---|---|
| `DatasetRef` | 数据中台 | 算法中台、AI 应用平台 | `dataset_id`、`version`、`schema_hash`、`rows`、`time_range`、`source`、`snapshot_hash`、`owner`、`license` |
| `FeatureRef` | 数据中台 | 算法中台 | `feature_set_id`、`version`、`definition_hash`、`dataset_refs[]`、`owner` |
| `ModelRef` | 算法中台 | AI 应用平台、TSP | `model_id`、`version`、`task`、`metrics`、`data_refs[]`、`code_ref`、`config_hash`、`stage`、`created_at` |
| `EvalReport` | 算法中台 | TSP、项目验收 | `eval_id`、`model_ref`、`slices`（车辆/场景/时间）、`metrics`、`pass`、`dataset_refs[]`、`report_url` |
| `AnswerRef` | AI 应用平台 | 用户、审计 | `answer_id`、`question`、`answer`、`evidence[]`、`model_refs[]`、`policy`、`confidence` |
| `ModelPackage` | 算法中台 | TSP、车端运行平台 | `package_id`、`model_ref`、`format`、`quant`、`runtime`、`input_spec`、`output_spec`、`size_bytes`、`sha256`、`manifest`、`signature`、`signing_key_id`、`approval_ref`；清单记录车型、硬件与运行时约束 |
| `DeployRef` | TSP | 车端运行平台、算法中台 | `deploy_id`、`package_id`、`targets[]`、`version`、`status`、`rollout`、`rollback_to`、`deployed_at`；`targets[]` 按设备关联激活状态、`active_package_id` 和最近回报时间 |
| `TelemetryRef` | 车端运行平台 | TSP、数据中台、算法中台 | `telemetry_id`、`device_id`、实际运行的 `package_id`、`window`、`metrics`、`anomalies[]`、`trace_id` |

## 6. 各平台适配清单

规范定一次，各平台自己实现适配层；这张表是「谁必须实现什么」的对账依据。

| 平台 | 必须自己实现 | 依赖规范 |
|---|---|---|
| 统一门户 | OIDC 客户端、BFF 会话、token 注入、菜单过滤 | realm、client_id、角色、token 策略 |
| 数据中台 | token 中间件、`DatasetRef`/`FeatureRef` SDK、`/healthz`、OTel 导出 | 契约 schema、trace 格式 |
| 算法中台 | token 中间件、`ModelRef`/`EvalReport`/`ModelPackage`、制包签名与发布审计 | 同上 |
| AI 应用平台 | token 中间件、`AnswerRef`、审计字段 | 同上 |
| 车端运行平台 | 设备 mTLS、包验签、兼容性检查、安装回退、状态回报；云端运行控制台校验人员 token | 同上 + 设备证书规则 |
| 车联网中台（TSP） | 人员 token 与设备证书校验、`DeployRef`/`TelemetryRef`、车队下发双人审批 | 同上 |

## 7. 环境与可观测（C0 / C2）

- **C0**：docker compose 起 IdP、Postgres、MinIO、portal 与 5 个服务；各云侧服务提供 `/healthz`，车端可用模拟器联调；`make up / down / clean / seed` 四个入口；密钥从 `.env.example` 复制，不入库。
- **C2**：OpenTelemetry 统一 trace；Prometheus + Grafana 指标；Loki 日志；GitHub Actions 跑单测与契约校验；portal → 平台 → 平台的调用链必须能在 trace 里串起来。

### 企业版参照

- **看得见**：开发者门户里的环境自助、流水线状态、trace 检索；统一登录与授权中心。
- **组件**：K8s + Argo CD、Vault / KMS、Prometheus / Grafana / Loki / Jaeger、企业 IdP（Okta / Azure AD）。
- **组织**：平台工程 / SRE / 安全合规。
- **依赖的隐形平台**：本身就是隐形平台层（IAM、CI/CD、可观测、密钥）。
- **与本文最小版的差异**：本规范只覆盖 compose、CI、IdP、trace 的最小闭环；企业版是独立的基础设施与治理体系。

完整对照（隐形平台、非功能、27 段映射）见[企业版参照](../企业版参照.md)。

## 8. 状态

| 项 | 值 |
|---|---|
| 段 | ⬜ 0/4 |
| 代码 | 无 |
| 最近完成 | — |

> 下一步：先落 C0 + C3（realm/客户端/角色），门户 P1 才有东西可接。
