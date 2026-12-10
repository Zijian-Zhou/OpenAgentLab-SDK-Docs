# Secure transport

## The SDK gateway

The platform's web port (8000) stays plain HTTP for its pages and internal APIs. The SDK API is served separately
by the **SDK gateway** over HTTPS, by default on port **8444**. The gateway serves only `/api/sdk/`; every other
path answers 404, so pages and session cookies never pass through it.

- Its certificate is issued by the **Registry CA** (the same CA as the Host gateway) and renewed automatically
  before it expires.
- The names the certificate is valid for are configured on the platform (`REGISTRY_SDK_GATEWAY_NAMES`; by default
  `localhost`, `127.0.0.1`, `host.docker.internal`, `sdkgate`). To reach the gateway from another machine, the
  platform administrator adds the Registry's host name or address there.
- Get the CA file from **Registry 管理 · API Token · 下载 Registry CA** (after signing in) or from an administrator
  (`manage.py sdk_gateway --print-ca`). The page and the gateway log show the CA fingerprint so you can compare it.

## What the SDK does

| Rule | Behaviour |
|---|---|
| No scheme in the URL | `https://` is used: `Client("agentlab.example.com:8444")` → `https://agentlab.example.com:8444`. |
| `verify=None` (default) | `AGENTLAB_CA_BUNDLE` if set, otherwise the system CAs; certificates are always verified. |
| `verify="ca.pem"` | Verify against that PEM file. A missing file raises `AgentLabError` (“CA bundle not found”). |
| `verify=False` | No verification, with a `UserWarning`. Avoid it. |
| `http://` to another machine | Refused before any request: `AgentLabError` (“Refusing to send the API token over plain HTTP …”). |
| `http://` to another machine with `allow_insecure=True` | Allowed, with a warning. Not recommended. |
| `http://localhost`, `http://127.0.0.1`, `http://[::1]` | Allowed, with a warning (this machine only). |
| Any other scheme | `AgentLabError` (“Unsupported URL scheme”). |

```python
# recommended
lab = agentlab.Client("https://agentlab.example.com:8444", token="alk_...",
                      verify="agentlab-registry-ca.pem")

# local development only
lab = agentlab.Client("http://localhost:8000", token="alk_...")                                     # warning
lab = agentlab.Client("http://dev.example.internal:8000", token="alk_...", allow_insecure=True)   # warning
```

## Server option `REGISTRY_SDK_REQUIRE_TLS`

A platform administrator can set `REGISTRY_SDK_REQUIRE_TLS=1` (off by default): the platform then accepts tokens over
plain HTTP only from loopback clients. Under Docker Desktop, a request from the host machine to a container arrives
from Docker's gateway address, not from `127.0.0.1`, so with this option even `http://localhost:8000` on the same
machine is refused; use `https://localhost:8444` instead.
