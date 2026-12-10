# 配置与连接

## 环境变量

| 变量 | 说明 |
|---|---|
| `AGENTLAB_URL` | 平台的 SDK 网关地址，例如 `https://agentlab.example.com:8444`；省略协议时使用 `https://`。未传 `url` 时读取。 |
| `AGENTLAB_TOKEN` | API Token（`alk_...`）。未传 `token` 时读取。 |
| `AGENTLAB_CA_BUNDLE` | 用于校验网关证书的 PEM 文件（通常为 Registry CA）。`verify` 为 `None` 时读取；未设置时使用系统 CA。 |

传给 `Client` 的参数优先于环境变量。

## `Client` 参数 {#client-arguments}

```python
agentlab.Client(url=None, token=None, *, timeout=60, verify=None, transport=None, check=True,
                allow_insecure=False)
```

| 参数 | 默认值 | 说明 |
|---|---|---|
| `url` | `AGENTLAB_URL` | 平台地址。省略协议时补 `https://`，并去掉末尾的 `/`。 |
| `token` | `AGENTLAB_TOKEN` | API Token。 |
| `timeout` | `60` | 单次 HTTP 请求的超时（秒），由内置传输层使用。 |
| `verify` | `None` | `None`：有 `AGENTLAB_CA_BUNDLE` 时用它，否则用系统 CA；路径：使用该 CA 文件（文件须存在）；`False`：不校验（发出警告）。 |
| `transport` | `None` | 自定义传输层，替代内置的 urllib 实现（测试、代理或高级用途）。 |
| `check` | `True` | 构造时调用 `info()` 检查 SDK API 版本。 |
| `allow_insecure` | `False` | 允许经 `http://` 访问本机以外的主机（发出警告），仅用于本地开发。 |

以下情况构造函数会抛出 `AgentLabError`：没有 URL 或 Token；URL 协议不是 `http` / `https`；明文 HTTP 指向其他主机而被拒绝
（见[安全传输](security.md)）；CA 文件不存在。`check=True` 时还会抛出 `info()` 的异常，例如 `IncompatiblePlatform`
或 `AuthenticationError`。

## 超时与等待

- `timeout` 限制每一次 HTTP 请求。
- 耗时操作由专门的等待方法轮询，各有自己的时限；超时抛出 `AgentLabError`：

| 方法 | 默认 `timeout` | 默认 `interval` |
|---|---|---|
| `lab.commands.wait(command)` | 600 秒 | 3 秒 |
| `lab.tasks.wait(task_id)` | 900 秒 | 5 秒 |
| `lab.runs.wait(run_id)` | 86400 秒（24 小时） | 15 秒 |

## 记录的键与分页

- 每条记录都是普通 `dict`。列表方法（`list()`、`items()`、`runs()`）会获取全部分页（平台的 `page_size` 上限为 500）。
- 不同资源定位记录的方式不同：

| 资源 | `get` / `update` / `delete` 接受的键 |
|---|---|
| LLM、Embedding、MCP 服务器、Judger、实验 | id 或名称 |
| Agent | 名称 |
| 数据集、Baseline、拓扑、运行 | 数字 id |
| 任务 | 任务 ID（UUID 字符串） |

## 自定义传输层

传输层是任意可调用对象 `transport(method, url, headers, body)`，返回一个带 `status`（int）、`headers`（dict）、
`body`（bytes）与 `json()` 的对象，例如 `agentlab._http.Response(status, headers, body)`。客户端会添加
`Authorization: Bearer <token>`、`Accept: application/json` 与 `User-Agent: open-agentlab/0.0.1` 请求头。

```python
import json
from agentlab._http import Response

def fake(method, url, headers, body):
    if url.endswith("/api/sdk/v1/"):
        return Response(200, {}, json.dumps({"platform": "0.3.13", "api": 1, "scopes": {}}).encode())
    return Response(404, {}, b'{"error": {"code": "not_found", "message": "no"}}')

lab = agentlab.Client("https://agentlab.example.com:8444", token="alk_...", transport=fake)
```

## 底层调用

路径相对于 `/api/sdk/v1/`：

```python
lab.get("me")
for agent in lab.paginate("agents", page_size=50):
    print(agent["name"])
```

`request`、`get`、`post`、`patch`、`delete` 与 `paginate` 的说明见 [Client](reference/client.md)。
