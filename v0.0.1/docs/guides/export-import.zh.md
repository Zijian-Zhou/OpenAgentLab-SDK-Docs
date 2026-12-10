# 导出与导入

实验与任务可以导出为 `.zip` 包，并在同一平台或其他平台导入：以只读方式查看结果（**回放**），或重新运行实验（**复现**）。

| scope | 用途 |
|---|---|
| `experiments:export` | `lab.experiments.export`、`lab.tasks.export` |
| `experiments:write` | `lab.experiments.import_package`（复现导入还会新建 Agent；示例脚本为此使用带 `agents:write` 的 Token） |
| `tasks:write` | `lab.tasks.import_package` |
| `agents:write` | 复现导入后的 `lab.agents.configure` / `unpause` |

## 导出

```python
path = lab.experiments.export("demo")                    # 当前目录下的 experiment-demo.zip
path = lab.experiments.export("demo", "demo.zip", replays=False)   # 不向 Agent 获取任务回放（更快）
path = lab.tasks.export(task_id, "task.zip")             # 默认文件名 task-<任务 ID 前 8 位>.zip
```

实验包包含：配置；数据集（元数据，上传的数据集另含样本）；Baseline 及其在本实验中的配置；Agent（配置中**不含** Key 与密码）；
拓扑；LLM / Embedding / Judger / MCP 条目（不含 Key，MCP 只含请求头名称）；运行、样本、任务树、Observation、任务回放、
分析，以及非内置插件的源文件。`manifest.json` 记录每个文件的 sha256 与字节数，未能获取的回放也记录在其中。

任务包结构相同，只包含一棵任务树（导出子任务时会导出其根任务的整棵树）。

## 导入

```python
exp = lab.experiments.import_package("demo.zip", mode="replay")                       # 只读
exp = lab.experiments.import_package("demo.zip", mode="replay", name="demo-copy", mount=True)
exp = lab.experiments.import_package("demo.zip", mode="reproduce", host="host-1")     # 重新运行
print(exp["notes"])
```

`file` 可以是路径或 `(filename, bytes)`。平台先按清单中的 sha256 逐一校验文件，被修改过的包会被拒绝。导入的记录
一律重新编号，原 id 保留在 `imported_from`（任务为 `metadata.imported`）中，因此同一个包可以重复导入。

=== "回放模式"

    - 实验为**只读**：结果、任务、Observation 与回放均保持导出时的状态。
    - Agent 以只读的导入记录出现（不占用本平台的 Agent 名称）。
    - `mount=True` 时同时挂载包内的插件。
    - 允许查看、导出、复用、归档与删除；其他修改抛出 `Conflict`，code 为 `replay`。

=== "复现模式"

    - 挂载插件，新建拓扑与条目（不含 Key）。
    - 在 `host` 指定的 Host Node 上新建 Agent，并立即**暂停**；重名时加后缀（`-2`、`-3` 等），拓扑与配置中的引用同步修改。
    - 包内不含任何 Key，缺少的 Key 列在 `notes` 中。补上 Key 后，任选其一：

    ```python
    cfg = lab.agents.config("Hub-2")["config"]
    cfg["llm"]["sk"] = "sk-..."
    lab.agents.configure("Hub-2", cfg)                      # 重建容器并运行
    # 或按现状恢复：
    lab.commands.wait(lab.agents.unpause("Hub-2"))
    ```

## 任务 {#tasks}

```python
task_zip = lab.tasks.export(task_id, "task.zip")
imported = lab.tasks.import_package("task.zip")         # {"task_id", "notes"}
lab.tasks.replay(imported["task_id"]).show()            # 使用包内保存的回放
```

导入的任务树为只读。SDK 0.0.1 没有删除导入的任务树、以及复现导入新建的 Agent 与拓扑的接口：请在平台页面删除
（Agent 也可用 `lab.agents.delete`）。

## 只导出配置

`lab.experiments.export_config(key)` / `import_config(config, name=None)` 只复制实验的配置 JSON，不含结果，参见
[实验与运行](experiments.md#whole-experiment)。

示例脚本：[`11_export_import.py`](../examples/11-export-import.md)。参考：[实验与运行](../reference/experiments.md)、
[资源](../reference/resources.md#tasks)。
