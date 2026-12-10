# agentlab.plugins

用于描述自定义插件（`<name>.conf.json` + `<name>.py`）并挂载的类，以及 `lab.plugins`。参见[插件指南](../guides/plugins.md)。

`KINDS` = `("base_agent", "llm", "embedding", "memory", "agent", "controller", "job")`。

## `Plugin`

基类，请使用其子类。类属性：

| 属性 | 默认值 | 说明 |
|---|---|---|
| `kind` | `None` | 由子类设置（`KINDS` 之一） |
| `name` | `None` | 插件名，必填 |
| `source` | `None` | `.py` 路径；相对路径以定义该类的文件所在目录为基准，找不到时以当前目录为基准；`None`：只上传 conf |
| `conf` | `{}` | `<name>.conf.json` 的内容（会加入 `name`） |

| 类方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `files()` | 在本地生成待上传的文件（不联网）。`kind` 不在 `KINDS` 中或未设置 `name` 时**抛出** `AgentLabError`；`source` 无法读取时抛出 `OSError`。 | `{"conf": (filename, bytes), "code": (filename, bytes)}`（有 `source` 时才有 `code`） | 无 |
| `register(client, replace=False)` | 挂载：`client.plugins.mount(kind, files(), replace=replace)`。`replace=True` 替换同名的控制器 / 作业。 | `{"kind", "name", ...}`（控制器 / 作业 / 记忆另有 `"baselines"`） | `plugins:mount` |
| `unregister(client)` | 卸载：`client.plugins.unmount(kind, name)`。其 Baseline 已有运行或插件正被使用时抛出 `Conflict`。 | `None` | `plugins:mount` |

## 子类

| 类 | `kind` |
|---|---|
| `BaseAgent` | `base_agent` |
| `LLM` | `llm` |
| `Embedding` | `embedding` |
| `Memory` | `memory` |
| `AgentConfig` | `agent` |
| `Controller` | `controller` |
| `Job` | `job` |

## `lab.plugins` {#lab-plugins}

`Plugins(client)`。

| 方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `list(kind=None)` | 按种类列出已挂载的插件，或只列一种。 | `{kind: [{"name", "label", "error", ...}]}` | `plugins:read` |
| `mount(kind, files, replace=False)` | 上传并挂载（`POST plugins/<kind>`，multipart）。`files`：`{"conf": 路径或 (filename, bytes), "code": ...}`。 | `dict` | `plugins:mount` |
| `unmount(kind, name)` | `DELETE plugins/<kind>/<name>`。 | `None` | `plugins:mount` |
