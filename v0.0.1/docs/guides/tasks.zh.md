# 任务与回放

`lab.tasks` 用于向 Agent 发送任务、跟踪任务并查看执行过程。任务按**任务 ID**（UUID 字符串）定位。

| scope | 用途 |
|---|---|
| `tasks:read` | `list`、`get`、`wait`、`replay` |
| `tasks:write` | `submit`、`import_package`（实验管理员角色） |
| `experiments:export` | `export` |

## 列出与获取

```python
roots = lab.tasks.list(roots=True)                 # 只列根任务
mine = lab.tasks.list(agent="Solver", status="running")
task = lab.tasks.get(roots[0]["id"])
```

## 提交与等待

`submit` 与实验样本走同一路径，把任务发给入口 Agent。不给 `mas` 时由该 Agent 独立完成（*single* 模式）；
给出 `mas`（拓扑名称）时，由该 Agent 交给这个 MAS 协同完成（*collaborative* 模式）。

```python
sent = lab.tasks.submit("Solver", "What is 17 * 23?")
done = lab.tasks.wait(sent["task_id"], timeout=900, interval=5)
print(done["status"], done["conclusion"])

lab.tasks.submit("Hub", "Plan a three-step study", mas="team", strategy="debate",
                 params={"max_depth": 1}, controller_params={})
```

任务记录在 Agent 上报后才出现；`wait` 会容忍最初的 `NotFound`，在任务状态不再是 `running`、`pending`、`submitted`
或 `working` 时返回任务记录。

## 回放数据

`replay(task_id)` 以 `Replay` 对象返回任务页回放所用的数据。平台向任务的执行 Agent 获取（含协作者返回的轨迹）；
导入的任务则使用包内保存的回放。

```python
replay = lab.tasks.replay(task_id)
print(replay)                                   # <Replay task='…' observations=42>
print(replay["task"]["status"], len(replay["observations"]))
print(replay.task, replay.observations[:1])     # 便捷属性
data = replay.data                              # 原样保留的 JSON（也可 dict(replay)）
```

JSON 包含以下键：`agent`、`task`、`observations`、`tasks`、`topology`、`usage`、`links`、`sample`。

!!! warning "回放不可用"
    Agent 无法提供数据时（离线、数据库已清除、导入的子任务而包内只有根任务的回放等），`replay` 抛出
    `AgentLabError`，`status` 为 502，`code` 为 `"replay_unavailable"`，`message` 与任务页的提示相同。

## 用 `show()` 可视化 {#visualise-with-show}

```python
path = replay.show()                         # 写入一个 HTML 文件（临时目录）并在浏览器中打开
path = replay.show("task.html", open_browser=False)   # 只写文件
path = replay.show(lang="zh")                # 中文页面（默认 lang="en"）
html = replay.to_html(title="My task")       # 以字符串返回页面
path = replay.save("task.html", lang="zh")   # 写入文件并返回绝对路径
model = replay.model()                       # 页面所画的数据：summary、agents、edges、links、messages、logs
```

在 Jupyter 中，`show()` 直接内联显示页面（给出 `path` 时同时写入文件）；`Replay` 对象本身也会内联显示。

页面默认为英文；`lang="zh"`（也接受 `"zh-CN"`）为中文，其他值抛出 `ValueError`。无论初始语言为何，页面顶部的
**EN / 中文** 切换按钮都能就地切换全部界面文字；任务数据（任务文本、消息、Observation）按原样显示。

页面是自包含的（内联 CSS、SVG 与 JavaScript，不访问网络），包括：

- **概要**：任务内容、状态、耗时、Tokens、最终答案。
- **拓扑**：参与的 Agent 为节点，按委派与消息连线并标注次数；拓扑中配置但未使用的连接以虚线表示。
- **消息流**：按时间排列的时序图，请求、回复与失败分别着色；点击箭头（或按 Enter）查看内容，长内容会截断。
- **日志**：Observation 表，可按 Agent、事件类型、状态与关键字筛选，逐行展开输入、输出与错误。

所有内容以 JSON 嵌入并经 `textContent` 渲染，任务文本中的 HTML 不会被执行。

## 导出与导入

`export(task_id, path=None)` 将任务所在的整棵任务树（从根任务起）写成 `.zip`；`import_package(file)` 以只读方式导入
这样的包及其回放。参见[导出与导入](export-import.md#tasks)。

## 从文件读取

字段可以来自 JSON 文件，Key 取自环境变量（`"${NAME}"`）。模板：[`task.json`](../config-files/templates.md#task)。规则见[配置文件](../config-files/index.md)。

```python
lab.tasks.submit(from_file="task.json")
```

示例脚本：[`07_tasks.py`](../examples/07-tasks.md)（`--show` 打开回放）。参考：[资源](../reference/resources.md#tasks)、
[agentlab.replay](../reference/replay.md)。
