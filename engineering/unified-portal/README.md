# 统一门户（Web Shell）—— 微前端基座 + SSO 接入

> 平台 Portal · **接入平台**（微前端基座 + SSO） · 状态 **⬜ 0/4**（设计，无实现）
> 依赖 [公共规范](../common/README.md)（IdP 与契约） ｜ 承载[车端运行](../vehicle-runtime-platform/README.md)、[数据中台](../vehicle-data-platform/README.md)、[算法中台](../vehicle-algorithm-platform/README.md)、[AI 应用](../ai-application-platform/README.md)和 [TSP](../vehicle-telematics-platform/README.md)的入口 ｜ 总图 [engineering](../README.md)

## 1. 职责与边界

一句话：**一个入口、一次登录**，统一承载 5 个平台与中台的入口。

| 做 | 不做 |
|---|---|
| 微前端基座、菜单、路由、子应用加载 | 数据、模型、知识、端侧的业务逻辑 |
| 登录 / 回调 / 会话 / 登出 / 401 回跳 | 训练、推理、存储 |
| 子应用注册表、版本与回滚 | 代替平台做权限判定（平台仍要二次校验） |
| 系统控制台入口（`/system`） | 业务 API 实现 |

## 2. 为什么单独成平台

五个子应用按不同季度接入，各自构建和发布。门户维护微前端容器、登录与注册表。

同时，SSO 只在壳里做一次：登录、会话、token、登出、401 全部由门户统一处理，平台不再各写一套登录页。

## 3. 架构

```text
浏览器
  └─ portal（Vue 3 + qiankun 基座）
       ├─ /data    → 数据中台子应用
       ├─ /model   → 算法中台子应用
       ├─ /app     → AI 应用子应用
       ├─ /edge    → 车端运行控制台
       └─ /system  → TSP 控制台
  portal BFF ── OIDC ── Keycloak（common C3）
       └─ /api/* ── 各平台 API（服务端注入 token）
```

**技术选型**：

| 方案 | 隔离 | 独立部署 | 学习成本 | 适用 |
|---|---|---|---|---|
| **qiankun**（推荐） | JS / CSS 沙箱 | 是 | 中 | 多个子应用独立发布 |
| wujie | iframe 沙箱 | 是 | 低 | 技术栈杂、需要强隔离 |
| Module Federation | 构建级共享 | 半 | 中高 | 同构栈、共享依赖多 |

推荐：**Vue 3 + Vite + qiankun**；子应用可以是 Vue 或 React，只要求导出标准生命周期。

### 企业版参照

- **看得见**：工作台首页、待办与消息、应用市场、全局搜索、按角色菜单；开发者侧服务目录与自助开通。
- **组件**：微前端壳或低代码工作台、企业 SSO（Keycloak / Okta / Azure AD）、API 网关（Kong / APISIX）、应用注册中心、埋点与审计。
- **组织**：企业 IT / 平台工程团队，按「平台即产品」运营入驻、SLA、版本公告。
- **依赖的隐形平台**：IAM / 权限中心、API 网关、可观测、CI/CD。
- **与本文最小版的差异**：多租户、应用市场、审批流、埋点、灰度发布；入口从 5 个到数百个。

完整对照（隐形平台、非功能、27 段映射）见[企业版参照](../企业版参照.md)。

## 4. 输入与输出

门户接收身份服务结果与子应用注册表，输出人员会话、按权限展示的菜单和控制台入口。

### 路由与子应用注册

| 路由 | 子应用 | 角色 |
|---|---|---|
| `/data/*` | 数据中台 | `data-viewer` / `data-operator` / `data-admin` |
| `/model/*` | 算法中台 | `model-viewer` / `model-trainer` / `model-admin` |
| `/app/*` | AI 应用平台 | `app-user` / `app-operator` / `app-admin` |
| `/edge/*` | 车端运行控制台 | `edge-operator` / `edge-admin` |
| `/system/*` | TSP 控制台 | `sys-operator` / `sys-admin` |

注册表 `apps.json`（基座构建时拉取，改注册表不用改基座代码）：

```json
[
  { "name": "data",   "route": "/data",   "entry": "https://cdn/data/",   "version": "1.0.0", "roles": ["data-viewer", "data-operator", "data-admin"] },
  { "name": "model",  "route": "/model",  "entry": "https://cdn/model/",  "version": "1.0.0", "roles": ["model-viewer", "model-trainer", "model-admin"] },
  { "name": "app",    "route": "/app",    "entry": "https://cdn/app/",    "version": "1.0.0", "roles": ["app-user", "app-operator", "app-admin"] },
  { "name": "edge",   "route": "/edge",   "entry": "https://cdn/edge/",   "version": "1.0.0", "roles": ["edge-operator", "edge-admin"] },
  { "name": "system", "route": "/system", "entry": "https://cdn/system/", "version": "1.0.0", "roles": ["sys-operator", "sys-admin"] }
]
```

## 5. 子应用契约

**生命周期**（qiankun 标准）：

```js
export async function bootstrap() {}
export async function mount(props) {}
export async function unmount(props) {}
```

**props**（壳 → 子应用）：

| 字段 | 说明 |
|---|---|
| `container` | 挂载节点 |
| `user` | `{ id, name }`，只读 |
| `roles` | 当前用户在**本应用**的角色 |
| `apiBase` | 本应用 API 前缀，如 `/api/data` |
| `locale` | 语言 |
| `onNavigate(path)` | 跨应用跳转（壳执行） |
| `onLogout()` | 触发统一登出 |
| `onToast(msg)` | 统一提示 |

**事件**（子应用 → 壳）：`lattice:navigate`、`lattice:logout`、`lattice:toast`、`lattice:session-expired`；全部走 `window` 自定义事件，命名空间固定，禁止共享全局 store。

**路由与样式**：壳拥有顶级路由，子应用使用自己的 basename（如 `/data`）；样式走 qiankun 沙箱 + CSS 变量（设计 token 由壳注入），子应用不得写全局 reset。

## 6. SSO 接入（P1）

> IdP、realm、客户端、角色、审计在 [公共规范 C3](../common/README.md)；这里只讲浏览器侧怎么接。

1. 浏览器访问 `/`；BFF 检查会话 cookie，没有 → `/auth/login`。
2. BFF 生成 `state` / `nonce` / PKCE，302 到 Keycloak `/authorize`。
3. 用户在 IdP 登录；回跳 `/auth/callback?code=…`。
4. BFF 用 `code + verifier` 换 token，**存服务端**（会话库），只给浏览器一个 `HttpOnly; SameSite=Lax; Secure` 的会话 cookie。
5. 壳调 `/auth/me` 拿用户与角色，渲染菜单，按注册表加载子应用。
6. 子应用调同源 `/api/{app}/*`；BFF 校验会话，取该平台的 access token（必要时做 token exchange）转发，**token 不进浏览器**。
7. access token 过期由 BFF 用 refresh token 续；刷新失败 → 清会话，回登录页并带 `continue`。
8. 登出：`/auth/logout` → IdP `end_session_endpoint` → 销毁会话 → 广播 `lattice:logout`，子应用清本地状态。
9. 任一 API 返回 401 → 壳跳登录并保留 `continue`，登录后回到原路由。

**安全基线**：会话 cookie HttpOnly / SameSite=Lax / Secure；状态变更请求带 CSRF token；CORS 白名单；不在 localStorage/sessionStorage 放 token；登录与登出都记审计。

## 7. 权限与菜单

- 壳从 `/auth/me` 拿角色，按 `apps.json` 的 `roles` 过滤菜单；
- 路由守卫：无角色直接 404/403，不加载子应用；
- 平台 API 仍要校验 `aud` 与角色（纵深防御，不信任壳的过滤）；
- 高风险动作（下发、回滚）由平台自己走审批，不由菜单控制。

## 8. 发布与回滚

- 5 个子应用各自构建、各自部署静态资源；基座只改 `apps.json` 的 `entry` / `version`；
- 子应用发布不需要重新构建基座；
- 回滚 = 注册表把 `version` 指回上一个可用版本；
- 壳与子应用约定 API 兼容窗口（至少保留一个 minor）。

## 9. 阶段与验收

| 段 | 能力 | 验收 | 状态 |
|---|---|---|---|
| **P0** | 基座与路由 | P0-1 基座启动，菜单按角色显示 5 个入口 · P0-2 一个空子应用可挂载/卸载且无残留 · P0-3 新增子应用只改 `apps.json` | ⬜ |
| **P1** | SSO 接入 | P1-1 登录 → 回调 → 会话建立 · P1-2 浏览器存储中无 token（只有 HttpOnly cookie）· P1-3 登出清会话并广播 · P1-4 401 带 `continue` 回登录 · P1-5 刷新由 BFF 完成，子应用无感 | ⬜ |
| **P2** | 子应用接入 | P2-1 数据中台、算法中台、AI 应用平台和车端运行控制台 4 个子应用均可挂载 · P2-2 子应用独立发布、基座不重建 · P2-3 跨应用跳转不丢会话 · P2-4 样式互不污染 | ⬜ |
| **P3** | 系统控制台 | P3-1 控制台展示下发/版本/健康 · P3-2 能触发一次回滚并留记录 · P3-3 仅 `sys-*` 角色可见可操作 | ⬜ |

## 10. 与相邻平台

- **公共规范**：提供 IdP、客户端注册、角色与审计；门户不自己存用户。
- **数据中台、算法中台、AI 应用平台与车端运行控制台**：提供子应用与各自 API。
- **TSP**：`/system` 控制台的数据来自它的账本与演练接口。
- **外部**：Keycloak 是唯一登录页；门户不实现密码逻辑。

## 11. 状态

| 项 | 值 |
|---|---|
| 段 | ⬜ 0/4 |
| 代码 | 无 |
| 下一步 | P0 + P1：基座 + 一个空子应用 + Keycloak 登录闭环 |
