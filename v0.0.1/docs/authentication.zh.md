# 认证与权限

## API Token

- Token 由**系统管理员**在平台「Registry 管理 · API Token」页面为指定用户签发：填写名称、勾选一个或多个 scope、
  设置到期日（也可不限）。
- Token（`alk_` 加随机字符串）明文**只在签发时显示一次**，平台只保存其哈希。Token 可随时吊销，平台记录最后使用时间。
- SDK 在每个请求中以 `Authorization: Bearer alk_...` 发送 Token。
- 签发、吊销以及使用 Token 进行的每次写操作都会写入平台的审计日志。

!!! warning "妥善保管 Token"
    从 `AGENTLAB_TOKEN`（或密钥管理工具）读取 Token，不要写死在代码里，不要提交到版本库，也不要经明文 HTTP
    发往其他主机。除非显式要求，SDK 会拒绝最后一种情况，参见[安全传输](security.md)。

## 生效权限

**Token 能做的事 = Token 的 scope ∩ 持有人当前角色允许的权限。** 只读用户的 Token 永远没有写权限；持有人角色降级后，
其已有 Token 的权限随之收缩。在 scope 之外，写操作仍遵循平台页面的角色规则（例如只有系统管理员可以修改 LLM 条目或挂载插件）。

`lab.me()` 返回用户、角色、Token 信息（名称、前缀、到期时间）与生效的 scope；`lab.info()["scopes"]` 列出平台支持的全部 scope。

## scope 一览

| scope | 允许的操作 | 角色下限 |
|---|---|---|
| `agents:read` / `agents:write` | 查看 / 新建、配置、启动、停止、删除 Agent | 只读 / 实验管理 |
| `plugins:read` / `plugins:mount` | 查看 / 上传并挂载（及卸载）自定义插件 | 只读 / 系统管理 |
| `llms:read` / `llms:write` | LLM、Embedding 条目 | 只读 / 系统管理 |
| `mcp:read` / `mcp:write` | MCP 服务器条目 | 只读 / 实验管理 |
| `datasets:read` / `datasets:write` | 数据集：查看 / 上传、导入、删除 | 只读 / 实验管理 |
| `baselines:read` / `baselines:write` | 查看 Baseline / 保留（SDK API 暂无使用它的端点；实验内的 Baseline 配置用 `experiments:write`） | 只读 / 实验管理 |
| `topologies:read` / `topologies:write` | MAS 拓扑 | 只读 / 实验管理 |
| `judgers:read` / `judgers:write` | LLM Judger | 只读 / 实验管理 |
| `tasks:read` / `tasks:write` | 查看任务与回放数据 / 提交任务、导入任务 | 只读 / 实验管理 |
| `experiments:read` / `experiments:write` | 查看 / 新建、配置、运行、复用、导入实验 | 只读 / 实验管理 |
| `experiments:export` | 导出实验、导出任务 | 只读 |
| `results:read` | 运行结果、样本、指标、分析数据 | 只读 |

`info()` 与 `me()` 只需任意有效 Token。每个 SDK 方法所需的 scope 见 [API 参考](reference/index.md)。

## 相关错误

| 情况 | 异常 |
|---|---|
| 缺少 Token，或 Token 无效、过期、已吊销 | `AuthenticationError`（HTTP 401） |
| Token 缺少所需 scope，或角色不允许该操作 | `PermissionDenied`（HTTP 403） |

参见[错误](errors.md)。
