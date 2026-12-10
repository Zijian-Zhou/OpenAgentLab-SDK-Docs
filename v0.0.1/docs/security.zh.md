# 安全传输

## SDK 网关

平台的 Web 端口（8000）仍为 HTTP，用于页面与内部 API。SDK API 由独立的 **SDK 网关**以 HTTPS 提供，默认端口为
**8444**。网关只服务 `/api/sdk/` 路径，其他路径一律返回 404，因此页面与会话 Cookie 不会经过它。

- 网关证书由 **Registry CA** 签发（与 Host 网关同一个 CA），到期前自动换发。
- 证书的有效名称在平台侧配置（`REGISTRY_SDK_GATEWAY_NAMES`，默认 `localhost`、`127.0.0.1`、`host.docker.internal`、
  `sdkgate`）。需要从其他机器访问时，由平台管理员加入 Registry 的主机名或地址。
- CA 文件可在登录后从「Registry 管理 · API Token · 下载 Registry CA」获取，或请管理员执行
  `manage.py sdk_gateway --print-ca` 导出。页面与网关日志会显示 CA 指纹，供你核对。

## SDK 的传输规则

| 规则 | 行为 |
|---|---|
| URL 未写协议 | 使用 `https://`：`Client("agentlab.example.com:8444")` → `https://agentlab.example.com:8444`。 |
| `verify=None`（默认） | 设置了 `AGENTLAB_CA_BUNDLE` 时用它，否则用系统 CA；始终校验证书。 |
| `verify="ca.pem"` | 用该 PEM 文件校验。文件不存在时抛出 `AgentLabError`（“CA bundle not found”）。 |
| `verify=False` | 不校验，并发出 `UserWarning`。应避免使用。 |
| `http://` 指向其他主机 | 在发出任何请求之前拒绝：`AgentLabError`（“Refusing to send the API token over plain HTTP …”）。 |
| `http://` 指向其他主机且 `allow_insecure=True` | 允许，但发出警告。不推荐。 |
| `http://localhost`、`http://127.0.0.1`、`http://[::1]` | 允许，但发出警告（仅限本机）。 |
| 其他协议 | `AgentLabError`（“Unsupported URL scheme”）。 |

```python
# 推荐写法
lab = agentlab.Client("https://agentlab.example.com:8444", token="alk_...",
                      verify="agentlab-registry-ca.pem")

# 仅限本地开发
lab = agentlab.Client("http://localhost:8000", token="alk_...")                                     # 警告
lab = agentlab.Client("http://dev.example.internal:8000", token="alk_...", allow_insecure=True)   # 警告
```

## 服务端选项 `REGISTRY_SDK_REQUIRE_TLS`

平台管理员可以设置 `REGISTRY_SDK_REQUIRE_TLS=1`（默认关闭）：此后平台只接受来自回环地址的明文 HTTP Token 请求。
在 Docker Desktop 下，从宿主机访问容器的请求来源是 Docker 网关地址而不是 `127.0.0.1`，因此开启该选项后，
即使在同一台机器上访问 `http://localhost:8000` 也会被拒绝，应改用 `https://localhost:8444`。
