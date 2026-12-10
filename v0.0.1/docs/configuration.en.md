# Configuration & connection

## Environment variables

| Variable | Meaning |
|---|---|
| `AGENTLAB_URL` | The platform's SDK gateway, e.g. `https://agentlab.example.com:8444`. Without a scheme, `https://` is used. Read when `url` is not given. |
| `AGENTLAB_TOKEN` | The API token (`alk_...`). Read when `token` is not given. |
| `AGENTLAB_CA_BUNDLE` | A PEM file (usually the Registry CA) to verify the gateway's certificate. Read when `verify` is `None`; unset: the system CAs. |

Values passed to `Client` win over the environment.

## `Client` arguments {#client-arguments}

```python
agentlab.Client(url=None, token=None, *, timeout=60, verify=None, transport=None, check=True,
                allow_insecure=False)
```

| Argument | Default | Meaning |
|---|---|---|
| `url` | `AGENTLAB_URL` | Platform address. `https://` is added when no scheme is given; a trailing `/` is removed. |
| `token` | `AGENTLAB_TOKEN` | API token. |
| `timeout` | `60` | Timeout of one HTTP request, in seconds (used by the built-in transport). |
| `verify` | `None` | `None`: `AGENTLAB_CA_BUNDLE` if set, else the system CAs. A path: that CA bundle (must exist). `False`: no verification (a warning). |
| `transport` | `None` | A custom transport instead of the built-in urllib one (tests, proxies, advanced use). |
| `check` | `True` | Call `info()` in the constructor and check the SDK API version. |
| `allow_insecure` | `False` | Allow `http://` to a host other than this machine (a warning). For local development only. |

The constructor raises `AgentLabError` when no URL or no token is available, when the URL scheme is not `http` or
`https`, when plain HTTP to another machine is refused (see [Secure transport](security.md)), or when the CA bundle
file does not exist. With `check=True` it also raises whatever `info()` raises, e.g. `IncompatiblePlatform` or
`AuthenticationError`.

## Timeouts and waiting

- `timeout` limits each single HTTP request.
- Long operations are polled by separate helpers with their own limits; each raises `AgentLabError` when its
  limit passes:

| Helper | Default `timeout` | Default `interval` |
|---|---|---|
| `lab.commands.wait(command)` | 600 s | 3 s |
| `lab.tasks.wait(task_id)` | 900 s | 5 s |
| `lab.runs.wait(run_id)` | 86400 s (24 h) | 15 s |

## Keys and pagination

- Every record is a plain `dict`. List methods (`list()`, `items()`, `runs()`) fetch all pages (`page_size`
  is at most 500 on the platform).
- How a record is addressed depends on the resource:

| Resource | Key accepted by `get` / `update` / `delete` |
|---|---|
| LLMs, Embeddings, MCP servers, Judgers, experiments | id or name |
| Agents | name |
| Datasets, Baselines, topologies, runs | numeric id |
| Tasks | task id (a UUID string) |

## Custom transport

A transport is any callable `transport(method, url, headers, body)` that returns an object with `status` (int),
`headers` (dict), `body` (bytes) and `json()`. `agentlab._http.Response(status, headers, body)` is such an object.
The client adds `Authorization: Bearer <token>`, `Accept: application/json` and
`User-Agent: open-agentlab/0.0.1` headers.

```python
import json
from agentlab._http import Response

def fake(method, url, headers, body):
    if url.endswith("/api/sdk/v1/"):
        return Response(200, {}, json.dumps({"platform": "0.3.13", "api": 1, "scopes": {}}).encode())
    return Response(404, {}, b'{"error": {"code": "not_found", "message": "no"}}')

lab = agentlab.Client("https://agentlab.example.com:8444", token="alk_...", transport=fake)
```

## Low-level calls

Paths are relative to `/api/sdk/v1/`:

```python
lab.get("me")
for agent in lab.paginate("agents", page_size=50):
    print(agent["name"])
```

See [Client](reference/client.md) for `request`, `get`, `post`, `patch`, `delete` and `paginate`.
