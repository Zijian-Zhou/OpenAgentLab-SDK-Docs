# 错误

平台以 `{"error": {"code", "message", "details"}}` 的形式返回错误，SDK 将其转换为异常。所有异常都继承自
`agentlab.AgentLabError`，均可从 `agentlab` 导入。

## 异常类

| 异常 | HTTP 状态 | 含义 |
|---|---|---|
| `AgentLabError` | 其他 / — | 所有 SDK 与平台错误的基类。也用于客户端问题：缺少 URL 或 Token、URL 不安全、CA 文件不存在、无法连接平台、等待超时、未安装 pandas、插件未设置 `name` 等。 |
| `ValidationError` | 400 | 平台拒绝输入；`details` 为字段到错误信息的映射。 |
| `AuthenticationError` | 401 | 缺少 Token，或 Token 无效、过期、已吊销。 |
| `PermissionDenied` | 403 | Token 缺少所需 scope，或持有人角色不允许该操作。 |
| `NotFound` | 404 | 记录不存在（或不可见）。 |
| `Conflict` | 409 | 与平台状态冲突，例如已归档（`archived`）或回放模式（`replay`）的实验、配置检查未通过就创建运行（`check_config`）、卸载其 Baseline 已有运行的插件。 |
| `IncompatiblePlatform` | — | 平台的 SDK API 版本不受本 SDK 支持（由 `info()` 抛出）。 |

其他 HTTP 状态码（例如 `lab.tasks.replay` 的 502 `replay_unavailable`）抛出 `AgentLabError` 本身。

## 属性

| 属性 | 含义 |
|---|---|
| `message` | 平台（或 SDK）给出的错误信息 |
| `status` | HTTP 状态码；客户端错误为 `None` |
| `code` | 平台的错误码（如 `"not_found"`、`"replay_unavailable"`），或 `None` |
| `details` | 附加信息的字典（没有时为 `{}`） |

`str(exc)` 的格式为 `HTTP <status> <code>: <message>`（缺少的部分省略）。错误响应不是平台格式时，`message` 取响应的
`detail` 字段或响应体的开头部分。

## 处理错误

```python
import agentlab

try:
    lab.experiments.create_runs("demo", baselines=["EoT"], datasets=["GSM8K"])
except agentlab.Conflict as exc:
    if exc.code == "check_config":
        print("请先检查配置：", lab.experiments.check("demo"))
    else:
        raise
except agentlab.ValidationError as exc:
    for field, problem in exc.details.items():
        print(field, problem)
except agentlab.PermissionDenied:
    print("Token 缺少 experiments:write")
except agentlab.AgentLabError as exc:          # 其他错误
    print(exc.status, exc.code, exc)
```
