# Client

```python
class agentlab.Client(url=None, token=None, *, timeout=60, verify=None, transport=None, check=True,
                      allow_insecure=False)
```

连接平台的 SDK API。参数说明见[配置与连接](../configuration.md#client-arguments)。

**异常**：没有 URL 或 Token、协议不是 `http`/`https`、明文 HTTP 指向其他主机被拒、CA 文件不存在时抛出
`AgentLabError`；`check=True` 时还会抛出 `info()` 的异常（如 `IncompatiblePlatform`、`AuthenticationError`）。

## 属性

| 属性 | 类型 | |
|---|---|---|
| `url` | `str` | 规范化后的平台地址（补全协议，去掉末尾 `/`） |
| `token` | `str` | API Token |
| `transport` | 可调用对象 | 当前使用的传输层 |
| `llms`、`embeddings` | `LLMs`、`Embeddings` | [LLM 与 Embedding 条目](resources.md#llms-and-embeddings) |
| `mcp`、`judgers` | `MCPServers`、`Judgers` | [MCP 服务器与 Judger](resources.md#mcp-servers-and-judgers) |
| `agents`、`commands` | `Agents`、`Commands` | [Agent](resources.md#agents)、[命令](resources.md#commands) |
| `datasets`、`baselines`、`topologies`、`tasks` | `Datasets`、`Baselines`、`Topologies`、`Tasks` | [资源](resources.md) |
| `plugins` | `Plugins` | [agentlab.plugins](plugins.md#lab-plugins) |
| `experiments`、`runs` | `Experiments`、`Runs` | [实验与运行](experiments.md) |

`repr(lab)` 为 `<agentlab.Client https://…>`。

## 平台信息

| 方法 | 返回值 | scope |
|---|---|---|
| `info()` | `{"platform", "api", "scopes"}`：平台版本、SDK API 版本、全部 scope 及其名称。首次调用后缓存。`api` 不受支持时（本 SDK 支持 `{1}`）**抛出** `IncompatiblePlatform`。 | 任意有效 Token |
| `me()` | `{"user", "role", "token": {"name", "prefix", "expires_at"}, "scopes"}`：Token 所代表的用户及生效的 scope | 任意有效 Token |

## 底层调用

路径相对于 `/api/sdk/v1/`（常量 `agentlab.client.API_PATH`）。

| 方法 | 说明 |
|---|---|
| `request(method, path, *, params=None, json_body=None, fields=None, files=None, raw=False)` | 发送一个请求。`params`：查询参数（值为 `None` 的会被丢弃）。`json_body`：以 JSON 发送。`fields` / `files`：以 `multipart/form-data` 发送（files：`{名称: 路径或 (filename, bytes)}`）。返回解码后的 JSON；`raw=True` 时返回原始 `Response`（`status`、`headers`、`body`）。HTTP ≥ 400 时抛出对应的异常。 |
| `get(path, **params)` | 带查询参数的 `GET`，返回 JSON。 |
| `post(path, json_body=None, **kwargs)` | `POST`；`kwargs` 传给 `request`（如 `fields=`、`files=`）。返回 JSON。 |
| `patch(path, json_body=None)` | 带 JSON 请求体的 `PATCH`，返回 JSON。 |
| `delete(path)` | `DELETE`，返回 `None`。 |
| `paginate(path, page_size=200, **params)` | 逐页产出分页列表（`{"count", "next", "results"}`）中每一项的生成器。 |

```python
for agent in lab.paginate("agents", page_size=50):
    print(agent["name"])
```

## 模块辅助函数（`agentlab.client`）

| 名称 | 说明 |
|---|---|
| `secure_url(url, allow_insecure=False)` | 规范化 URL：无协议时补 `https://`；明文 HTTP 指向其他主机时拒绝（除非 `allow_insecure=True`）；使用 HTTP 时发出警告。可能抛出 `AgentLabError`。 |
| `ca_bundle(verify)` | 实际使用的 `verify` 值：`None` 时为 `AGENTLAB_CA_BUNDLE` 或 `True`；`False` 时发出警告。 |
| `API_PATH` | `"/api/sdk/v1/"` |
| `SUPPORTED_API` | `{1}` |
| `LOCAL_HOSTS` | `{"localhost", "127.0.0.1", "::1"}` |

## 传输层（`agentlab._http`）

私有模块，为自定义传输层与测试而记录。

| 名称 | 说明 |
|---|---|
| `UrllibTransport(timeout=60, verify=True)` | 内置传输层。`verify`：`True`（系统 CA）、CA 文件路径（不存在时抛出 `AgentLabError`）或 `False`。以 `transport(method, url, headers, body)` 调用；无法连接时抛出 `AgentLabError("Cannot reach the platform at …")`。 |
| `Response(status, headers, body)` | 响应对象；`json()` 解码响应体（为空时返回 `None`）。 |
| `multipart(fields, files)` | 为表单字段与文件生成 `(body, content_type)`。 |
| `raise_for(response)` | 状态码 ≥ 400 时抛出对应的异常。 |
| `join(base, path, params=None)` | 拼接 URL 与查询字符串。 |
