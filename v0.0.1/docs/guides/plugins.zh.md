# 插件与 `register()`

自定义插件由 `<name>.conf.json` 与 `<name>.py` 两个文件组成，挂载到平台的插件目录后由 Host Node 同步到各 Agent。
`.py` **在 Agent 上运行**，因此应基于平台自己的基类编写（`from Controllers import Controller`、`from LLMs import LLM`、
`from Embeddings import Embedding`、`from Memory import ...`），而不是基于本 SDK。`agentlab.plugins` 中的类只负责
描述这对文件并完成挂载。

| scope | 用途 |
|---|---|
| `plugins:read` | `lab.plugins.list` |
| `plugins:mount` | `register`、`unregister`、`lab.plugins.mount` / `unmount`（仅系统管理员） |

## 插件种类

| 类 | `kind` | 作用 |
|---|---|---|
| `plugins.BaseAgent` | `base_agent` | BaseAgent 实现（必须有 `.py`） |
| `plugins.LLM` | `llm` | LLM 提供方实现 |
| `plugins.Embedding` | `embedding` | Embedding 提供方实现 |
| `plugins.Memory` | `memory` | 记忆机制 |
| `plugins.AgentConfig` | `agent` | Agent 配置模板 |
| `plugins.Controller` | `controller` | MAS 控制器（`.py` 必须 `from Controllers import Controller`，且包含 `conf["class"]` 指定的类） |
| `plugins.Job` | `job` | 实验作业（`conf` 必须有 `repo` 与 `entry`） |

MCP 服务器不是插件（见 [MCP 服务器](mcp.md)），数据集适配器不能上传。

## 描述与注册

继承上述类之一并设置三个类属性：

| 属性 | 说明 |
|---|---|
| `name` | 插件名（小写字母、数字与下划线） |
| `source` | `.py` 的路径。相对路径以定义该类的文件所在目录为基准（找不到时以当前目录为基准）；为 `None` 时只上传 conf。 |
| `conf` | 写入 `<name>.conf.json` 的字典；`name` 会自动加入 |

```python
from agentlab import plugins

class Vote(plugins.Controller):
    name = "vote"
    source = "vote.py"                    # 与本脚本在同一目录
    conf = {"class": "Vote", "label": "Majority vote"}

print(Vote.files())                       # {"conf": ("vote.conf.json", b"..."), "code": ("vote.py", b"...")}，不联网
Vote.register(lab)                        # 挂载
Vote.register(lab, replace=True)          # 控制器 / 作业：替换同名插件
print(lab.plugins.list("controller"))
Vote.unregister(lab)
```

`.py`（此处为 `vote.py`）是 Agent 实际运行的代码，例如：

```python
from Controllers import Controller

class Vote(Controller):
    def select_agents(self, view):
        limit = min(int(self.params.get("max_agents", 3)), view["max_subtasks"])
        chosen = [item["name"] for item in view["candidates"]][:limit]
        return {"agents": chosen, "reason": f"first {len(chosen)} candidates"}
```

`register` 返回 `{"kind", "name", ...}`；控制器、作业与记忆插件还会返回 `"baselines"`。

## 成为 Baseline 的插件 {#plugins-that-become-baselines}

`conf` 中带有 `baseline` 对象的控制器或作业，挂载后会作为已挂载的 Baseline 出现在列表中：

```python
class Vote(plugins.Controller):
    name = "vote"
    source = "vote.py"
    conf = {"class": "Vote", "label": "Majority vote",
            "baseline": {"datasets": ["GSM8K"], "run": {}}}
```

该 Baseline 一旦有运行，卸载就会被拒绝，抛出 `Conflict`（HTTP 409）。被条目使用中的 LLM 与 Embedding 插件同样不能卸载；
`base_agent` 插件只能在平台页面删除。

## 底层接口

```python
lab.plugins.list()                                 # {kind: [{"name", "label", "error", ...}]}
lab.plugins.list(kind="memory")
lab.plugins.mount("controller", {"conf": "vote.conf.json", "code": "vote.py"}, replace=False)
lab.plugins.unmount("controller", "vote")
```

`mount` 中的每个文件可以是路径或 `(filename, bytes)`。

示例脚本：[`08_plugins_register.py`](../examples/08-plugins-register.md) 与 `examples/plugins/sdk_example_vote.py`。
参考：[agentlab.plugins](../reference/plugins.md)。
