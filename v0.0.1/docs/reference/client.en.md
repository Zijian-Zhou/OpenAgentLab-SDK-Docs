# Client

```python
class agentlab.Client(url=None, token=None, *, timeout=60, verify=None, transport=None, check=True,
                      allow_insecure=False)
```

Connects to the platform's SDK API. Arguments are described in
[Configuration & connection](../configuration.md#client-arguments).

**Raises** `AgentLabError` when no URL or token is available, the scheme is not `http`/`https`, plain HTTP to
another machine is refused, or the CA bundle does not exist; with `check=True`, whatever `info()` raises
(e.g. `IncompatiblePlatform`, `AuthenticationError`).

## Attributes

| Attribute | Type | |
|---|---|---|
| `url` | `str` | The normalised platform URL (scheme added, no trailing `/`) |
| `token` | `str` | The API token |
| `transport` | callable | The transport in use |
| `llms`, `embeddings` | `LLMs`, `Embeddings` | [LLM & Embedding entries](resources.md#llms-and-embeddings) |
| `mcp`, `judgers` | `MCPServers`, `Judgers` | [MCP servers and Judgers](resources.md#mcp-servers-and-judgers) |
| `agents`, `commands` | `Agents`, `Commands` | [Agents](resources.md#agents), [Commands](resources.md#commands) |
| `datasets`, `baselines`, `topologies`, `tasks` | `Datasets`, `Baselines`, `Topologies`, `Tasks` | [Resources](resources.md) |
| `plugins` | `Plugins` | [agentlab.plugins](plugins.md#lab-plugins) |
| `experiments`, `runs` | `Experiments`, `Runs` | [Experiments & Runs](experiments.md) |

`repr(lab)` is `<agentlab.Client https://…>`.

## Platform

| Method | Returns | Scope |
|---|---|---|
| `info()` | `{"platform", "api", "scopes"}`: platform version, SDK API version, every scope with its label. Cached after the first call. **Raises** `IncompatiblePlatform` if `api` is not supported (this SDK supports `{1}`). | any valid token |
| `me()` | `{"user", "role", "token": {"name", "prefix", "expires_at"}, "scopes"}`: who the token acts as and its effective scopes | any valid token |

## Low-level calls

Paths are relative to `/api/sdk/v1/` (constant `agentlab.client.API_PATH`).

| Method | Description |
|---|---|
| `request(method, path, *, params=None, json_body=None, fields=None, files=None, raw=False)` | Send one request. `params`: query string (`None` values dropped). `json_body`: sent as JSON. `fields` / `files`: sent as `multipart/form-data` (files: `{name: path or (filename, bytes)}`). Returns the decoded JSON, or the raw `Response` (`status`, `headers`, `body`) when `raw=True`. Raises the mapped exception for HTTP ≥ 400. |
| `get(path, **params)` | `GET` with query parameters; returns JSON. |
| `post(path, json_body=None, **kwargs)` | `POST`; `kwargs` are passed to `request` (e.g. `fields=`, `files=`). Returns JSON. |
| `patch(path, json_body=None)` | `PATCH` with a JSON body; returns JSON. |
| `delete(path)` | `DELETE`; returns `None`. |
| `paginate(path, page_size=200, **params)` | Generator over every item of a paginated list (`{"count", "next", "results"}`), page by page. |

```python
for agent in lab.paginate("agents", page_size=50):
    print(agent["name"])
```

## Module helpers (`agentlab.client`)

| Name | Description |
|---|---|
| `secure_url(url, allow_insecure=False)` | The normalised URL: `https://` added when there is no scheme; plain HTTP to another machine refused unless `allow_insecure=True`; warnings for HTTP. Raises `AgentLabError`. |
| `ca_bundle(verify)` | The effective `verify` value: for `None`, `AGENTLAB_CA_BUNDLE` or `True`; warns for `False`. |
| `API_PATH` | `"/api/sdk/v1/"` |
| `SUPPORTED_API` | `{1}` |
| `LOCAL_HOSTS` | `{"localhost", "127.0.0.1", "::1"}` |

## Transport (`agentlab._http`)

Private module, documented for custom transports and tests.

| Name | Description |
|---|---|
| `UrllibTransport(timeout=60, verify=True)` | The built-in transport. `verify`: `True` (system CAs), a CA bundle path (raises `AgentLabError` if missing) or `False`. Called as `transport(method, url, headers, body)`; connection failures raise `AgentLabError("Cannot reach the platform at …")`. |
| `Response(status, headers, body)` | A response; `json()` decodes the body (or `None` when empty). |
| `multipart(fields, files)` | `(body, content_type)` for form fields and files. |
| `raise_for(response)` | Raises the mapped exception for status ≥ 400. |
| `join(base, path, params=None)` | URL joining with a query string. |
