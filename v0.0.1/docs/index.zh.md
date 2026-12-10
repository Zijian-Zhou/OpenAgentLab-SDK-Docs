# open-agentlab

**open-agentlab** 是 AgentLab（Internet of Agents 测试平台）的 Python SDK，安装包名为 `open-agentlab`，导入名为
`agentlab`。它通过平台的 SDK API（`/api/sdk/v1/`），让你在 Python 中：

- 管理 Agent、LLM 与 Embedding 条目、MCP 服务器、LLM Judger、数据集、Baseline 与 MAS 拓扑；
- 向 Agent 提交任务（单 Agent 或协同），并把任务回放生成为离线 HTML 页面查看；
- 挂载自定义插件（控制器、作业、记忆、LLM / Embedding 实现、BaseAgent、Agent 配置模板）；
- 新建、配置、检查并运行实验，获取扁平化的结果表并进行分析；
- 将实验与任务导出为包，在其他平台以只读的回放模式或可重新运行的复现模式导入。

```python
import agentlab

lab = agentlab.Client()          # 读取 AGENTLAB_URL / AGENTLAB_TOKEN / AGENTLAB_CA_BUNDLE
print(lab.me())                  # Token 所属用户、角色与生效的 scope
for agent in lab.agents.list():
    print(agent["name"], agent["status"])
```

## 特性

| | |
|---|---|
| **零依赖** | 核心只用 Python 标准库；可选安装 pandas（`open-agentlab[analysis]`）以获得 DataFrame。 |
| **按 scope 授权** | 每个调用都需要相应的 Token scope；实际权限为 Token 的 scope 与持有人角色的交集。 |
| **默认安全** | 经 HTTPS 访问平台的 SDK 网关，用 Registry CA 校验证书，绝不经明文 HTTP 向其他主机发送 Token。 |
| **以类描述插件** | 用一个 Python 类描述 `<name>.conf.json` + `<name>.py`，一次 `register()` 即可挂载。 |
| **实验全流程** | 数据集、Baseline、配置检查、保存运行、等待完成、结果行、平台分析。 |
| **可复现** | 导出带 sha256 清单、不含密钥的包；以回放或复现模式导入。 |
| **统一的错误模型** | 平台错误转换为带 `status`、`code`、`message`、`details` 的异常。 |

## 接下来

- 初次使用：先看[安装](installation.md)，再看[快速开始](quickstart.md)。
- 安全连接：[配置与连接](configuration.md)、[认证与权限](authentication.md)、[安全传输](security.md)。
- 按任务查阅：从 [Agent](guides/agents.md) 或[实验与运行](guides/experiments.md)开始。
- 全部类与方法：[API 参考](reference/index.md)。
- 可运行的脚本：[示例](examples/index.md)。

!!! note "版本"
    本文档对应 **open-agentlab 0.0.1**，使用 AgentLab 平台 **0.3.13** 及以上版本的 SDK API **v1**。
    参见[版本兼容](compatibility.md)。
