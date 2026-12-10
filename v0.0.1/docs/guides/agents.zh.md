# Agent

`lab.agents` 用于新建并运行 Agent：Agent 是 Host Node 上的容器，各自带有 LLM、BaseAgent 与配置。Agent 按**名称**定位。

| scope | 用途 |
|---|---|
| `agents:read` | `list`、`get`、`config`、`lab.commands.get` / `wait` |
| `agents:write` | `check`、`create`、`configure`、`start`、`stop`、`restart`、`rebuild`、`unpause`、`remove_container`、`delete`（实验管理员角色） |

## 列出与查看

```python
for agent in lab.agents.list():                  # 在用的 Agent
    print(agent["name"], agent["status"])
retired = lab.agents.list(retired=True)          # 包含已退役的 Agent
print(lab.agents.get("Solver"))
cfg = lab.agents.config("Solver")                # 当前生效的配置（密钥已掩码）及其版本
```

## 新建

`create` 执行与平台「新建 Agent」向导相同的检查。`check` 只做检查、不创建任何东西（dry run），返回检查后的配置（密钥已掩码）。

```python
lab.agents.check("Solver", host="host-1", llm="my-llm", base_agent="agentlab")     # dry run
made = lab.agents.create("Solver", host="host-1", llm="my-llm", base_agent="agentlab",
                         config={"agent": {"description": "A math solver"}})
lab.commands.wait(made["command"])               # 在 Host Node 上建好容器
```

`host`、`llm` 与 `base_agent` 按名称给出（Host Node 与 LLM 也可用 id）。可选的关键字参数：

| 选项 | 说明 |
|---|---|
| `port` | Agent 端口 |
| `image` | 容器镜像 |
| `llm_api_key` | 为该 LLM 单独指定的 Key，代替条目中的 Key |
| `base_agent_params` | BaseAgent 参数（字典） |
| `template` | Agent 配置模板（`agent` 类插件） |
| `config` | 合并进配置的字典 |
| `memory` | `{"plugin", "params", "embedding"}` |
| `mcp_servers` | MCP 服务器名称列表 |
| `web_enabled`、`web_password` | Agent 的 Web 页面及其密码 |

`create` 返回 `{"agent", "command"}`；`dry_run=True`（即 `check`）时只返回检查后的掩码配置。

## 命令：Host Node 上的异步工作

Host Node 上的工作是异步的。`create`、`start`、`stop`、`restart`、`rebuild`、`unpause` 与 `remove_container`
返回一个**命令**（`{"kind", "id", "status", "done", ...}`），用 `lab.commands` 跟踪：

```python
command = lab.agents.restart("Solver")
print(lab.commands.get(command))                 # 查询一次当前状态
state = lab.commands.wait(command, timeout=600, interval=3)   # 等到完成；超时抛出 AgentLabError
print(state["status"])
```

## 配置

`configure` 保存一个新的配置版本并重建容器。原样传回的掩码密钥保留其已保存的值。

```python
cfg = lab.agents.config("Solver")["config"]
cfg["agent"]["description"] = "A careful math solver"
lab.agents.configure("Solver", cfg, notes="update description")
```

## 生命周期

```python
lab.commands.wait(lab.agents.stop("Solver"))
lab.commands.wait(lab.agents.start("Solver"))
lab.commands.wait(lab.agents.rebuild("Solver", image=None))   # image="..." 更换镜像
lab.commands.wait(lab.agents.remove_container("Solver"))      # 只移除容器，保留记录与数据
lab.agents.delete("Solver")                                   # 删除记录、容器与数据
```

- 存在关联任务时，`delete` 会被拒绝。
- `unpause` 用于恢复复现导入时以暂停状态创建的 Agent，参见[导出与导入](export-import.md)。

## 从文件读取

字段可以来自 JSON 文件，Key 取自环境变量（`"${NAME}"`）。模板：[`agent.json`](../config-files/templates.md#agent)、[`agent-config.json`](../config-files/templates.md#agent-config)。规则见[配置文件](../config-files/index.md)。

```python
lab.agents.check(from_file="agent.json")                       # config 指向同目录的 "agent-config.json"
lab.agents.config("Solver", path="solver.json")                # 保存、修改，然后：
lab.agents.configure("Solver", "solver.json")
```

示例脚本：[`03_agents.py`](../examples/03-agents.md)。参考：[资源](../reference/resources.md#agents)。
