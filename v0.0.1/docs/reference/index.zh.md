# API 参考

`open-agentlab` 0.0.1 的全部公开接口，依据源码编写。记录均为平台返回的普通 `dict`；表中列出的是 SDK 自身依赖的字段。

## 包结构

| 名称 | 说明 |
|---|---|
| `agentlab.Client` | 入口：连接、底层调用与各资源属性。[Client](client.md) |
| `lab.llms`、`lab.embeddings`、`lab.mcp`、`lab.judgers`、`lab.agents`、`lab.commands`、`lab.datasets`、`lab.baselines`、`lab.topologies`、`lab.tasks` | 资源对象（`agentlab.resources`）。[资源](resources.md) |
| `lab.plugins`、`agentlab.plugins` | 插件挂载与插件描述类。[agentlab.plugins](plugins.md) |
| `lab.experiments`、`lab.runs` | 实验与运行（`agentlab.experiments`）。[实验与运行](experiments.md) |
| `agentlab.analysis` | 在本地对结果行与样本做统计。[agentlab.analysis](analysis.md) |
| `agentlab.configfile` | 从 JSON 文件读取配置（注释、用环境变量填入 `${NAME}`）。[配置文件](../config-files/index.md) |
| `agentlab.replay` | `Replay` 与离线回放页面。[agentlab.replay](replay.md) |
| `agentlab.AgentLabError` 及其子类 | 异常。[错误](../errors.md) |
| `agentlab.__version__` | `"0.0.1"` |

`agentlab.__all__` = `Client`、`AgentLabError`、`AuthenticationError`、`Conflict`、`IncompatiblePlatform`、
`NotFound`、`PermissionDenied`、`ValidationError`、`analysis`、`plugins`、`replay`、`__version__`。

## 约定 {#conventions}

- **scope**：平台对该调用要求的 API Token scope。写操作可能还要求角色（实验管理员或系统管理员），
  参见[认证与权限](../authentication.md)。
- **异常**：所有访问平台的方法都可能抛出[错误](../errors.md)一页中的异常：`ValidationError`（400）、
  `AuthenticationError`（401）、`PermissionDenied`（403）、`NotFound`（404）、`Conflict`（409），以及
  `AgentLabError`（其他状态码、网络错误）。表中只列出额外的情况。
- **键**：定位记录的方式：id 或名称（LLM、Embedding、MCP 服务器、Judger、实验）、名称（Agent）、数字 id
  （数据集、Baseline、拓扑、运行）或任务 ID（任务）。
- 表中的**路径**相对于 `/api/sdk/v1/`。
