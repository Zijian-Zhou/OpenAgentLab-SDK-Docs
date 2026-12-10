# Version compatibility

| open-agentlab | AgentLab platform | SDK API | Python |
|---|---|---|---|
| 0.0.1 | 0.3.13 or newer | v1 | 3.9 or newer |

When a `Client` is created with `check=True` (the default), it requests `GET /api/sdk/v1/`, which answers
`{"platform", "api", "scopes"}`. If `api` is not in the versions this SDK supports (`agentlab.client.SUPPORTED_API`,
`{1}` for 0.0.1), the constructor raises `IncompatiblePlatform`. With `check=False` the check runs on the first
`info()` call instead.

Optional dependency: pandas 1.5 or newer (`open-agentlab[analysis]`) for `as_dataframe=True`.
