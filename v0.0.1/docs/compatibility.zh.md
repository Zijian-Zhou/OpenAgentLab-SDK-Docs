# 版本兼容

| open-agentlab | AgentLab 平台 | SDK API | Python |
|---|---|---|---|
| 0.0.1 | 0.3.13 及以上 | v1 | 3.9 及以上 |

以 `check=True`（默认）创建 `Client` 时，SDK 请求 `GET /api/sdk/v1/`，平台返回 `{"platform", "api", "scopes"}`。
若 `api` 不在本 SDK 支持的版本中（`agentlab.client.SUPPORTED_API`，0.0.1 为 `{1}`），构造函数抛出
`IncompatiblePlatform`。`check=False` 时，这一检查改在首次调用 `info()` 时进行。

可选依赖：pandas 1.5 及以上（`open-agentlab[analysis]`），用于 `as_dataframe=True`。
