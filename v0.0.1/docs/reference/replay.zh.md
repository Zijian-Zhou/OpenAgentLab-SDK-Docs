# agentlab.replay

任务的回放数据（`lab.tasks.replay(task_id)`）及其离线视图。参见[任务与回放](../guides/tasks.md#visualise-with-show)。

## `Replay`

```python
class agentlab.replay.Replay(data, task_id=None)
```

回放 JSON 的只读映射（`replay["task"]`、`replay.get("observations")`、`dict(replay)`、`len(replay)`、按键迭代）。
`task_id` 默认取 `data["task"]["id"]`。平台返回的 JSON 键为 `agent`、`task`、`observations`、`tasks`、`topology`、
`usage`、`links`、`sample`。

| 成员 | 说明 | 返回值 |
|---|---|---|
| `data` | 原样保留的 JSON（不是 dict 时为空 dict）。 | `dict` |
| `task_id` | 任务 ID。 | `str` 或 `None` |
| `task`（属性） | `data["task"]` 或 `{}`。 | `dict` |
| `observations`（属性） | `data["observations"]` 或 `[]`。 | `list` |
| `model()` | 页面所画的数据：`summary`、`agents`、`edges`、`links`、`messages`、`logs`（见 `view_model`）。 | `dict` |
| `to_html(title=None, lang="en")` | 语言为 `lang` 的自包含页面；默认标题为 `AgentLab task replay <id>`（`"zh"` 时为 `AgentLab 任务回放 <id>`）。 | `str` |
| `save(path=None, lang="en")` | 将页面写入 `path`（默认在临时目录新建 `agentlab-replay-<id>-….html`）。 | 绝对路径 `str` |
| `show(path=None, open_browser=True, lang="en")` | 在 Jupyter 中：内联显示（给出 `path` 时同时写入文件）。其他环境：写入 `path`（或临时文件），并在 `open_browser=True` 时用浏览器打开。 | 路径 `str`；仅内联显示时为 `None` |
| `_repr_html_(lang="en")` | Jupyter 显示：把页面放在 `iframe` 中。 | `str` |

`lang` 取 `"en"`（默认）或 `"zh"`（也接受 `"zh-CN"` 等写法），其他值抛出 `ValueError`。每个页面都带有
**EN / 中文** 切换按钮与两种语言的界面词典，读者可就地切换界面语言；任务数据不会被翻译。

`repr(replay)` 为 `<Replay task='…' observations=N>`。

## 模块函数

| 名称 | 说明 |
|---|---|
| `view_model(data)` | 由回放 JSON 推导页面数据（容忍缺失字段）：`summary`（id、任务、状态、Agent、模式、MAS、策略、时间、耗时、Tokens、LLM 调用数、子任务数、答案、错误）、`agents`（`name`、`initiator`、`active`）、`edges`（`source`、`target`、`messages`、`delegations`、`kinds`）、`links`（拓扑中启用的连接）、`messages`（时序图条目）、`logs`（Observation 行）。 |
| `render_html(data, title=None, lang="en")` | 以字符串返回语言为 `lang` 的页面（内联 CSS、SVG 与原生 JavaScript，不访问网络）。 |
| `page_lang(lang)` | 将语言规范化为 `"en"` 或 `"zh"`，其他值抛出 `ValueError`。 |
| `LANGS`、`TITLES` | `("en", "zh")`；各语言的默认页面标题。 |
| `in_notebook()` | 在 Jupyter 内核中为 `True`（终端 IPython 中为 `False`）。 |
| `field(row, key)` | `row[key]`，或解码后的 `row[key + "_json"]`。 |
| `millis(value)` | 将 ISO 时间戳转换为毫秒级 epoch（无时区时按 UTC），无法解析时为 `None`。 |
| `clip(value, limit=TEXT_LIMIT)` | 页面用文本：字符串原样保留，其他值转为缩进的 JSON，最多 `limit` 个字符。 |
| `TEXT_LIMIT` | `4000`：页面中每条消息 / 输入 / 输出保留的字符数。 |

数据以无法提前结束 `<script>` 元素的 JSON 形式嵌入，并经 `textContent` 渲染，因此任务文本中的 HTML 只会被显示，不会被执行。
