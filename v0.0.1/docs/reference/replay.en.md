# agentlab.replay

A task's replay data (`lab.tasks.replay(task_id)`) and an offline view of it. See
[Tasks & replay](../guides/tasks.md#visualise-with-show).

## `Replay`

```python
class agentlab.replay.Replay(data, task_id=None)
```

A read-only mapping over the replay JSON (`replay["task"]`, `replay.get("observations")`, `dict(replay)`,
`len(replay)`, iteration over keys). `task_id` defaults to `data["task"]["id"]`. The JSON keys returned by the
platform are `agent`, `task`, `observations`, `tasks`, `topology`, `usage`, `links`, `sample`.

| Member | Description | Returns |
|---|---|---|
| `data` | The JSON as received (an empty dict if it was not a dict). | `dict` |
| `task_id` | The task id. | `str` or `None` |
| `task` (property) | `data["task"]` or `{}`. | `dict` |
| `observations` (property) | `data["observations"]` or `[]`. | `list` |
| `model()` | What the page draws: `summary`, `agents`, `edges`, `links`, `messages`, `logs` (see `view_model`). | `dict` |
| `to_html(title=None, lang="en")` | The self-contained page in `lang`; default title `AgentLab task replay <id>` (`AgentLab 任务回放 <id>` for `"zh"`). | `str` |
| `save(path=None, lang="en")` | Write the page to `path` (default: a new file `agentlab-replay-<id>-….html` in the temp folder). | absolute path `str` |
| `show(path=None, open_browser=True, lang="en")` | In Jupyter: displayed inline (and written to `path` when given). Elsewhere: written to `path` (or a temp file) and opened with the browser unless `open_browser=False`. | path `str`, or `None` when only displayed inline |
| `_repr_html_(lang="en")` | Jupyter display: the page in an `iframe`. | `str` |

`lang` is `"en"` (default) or `"zh"` (`"zh-CN"` and similar are accepted); other values raise `ValueError`. Every
page also carries an **EN / 中文** switch and both UI dictionaries, so the reader can change the UI language in
place; the task data is not translated.

`repr(replay)` is `<Replay task='…' observations=N>`.

## Module functions

| Name | Description |
|---|---|
| `view_model(data)` | Derives the page's data from the replay JSON (missing fields tolerated): `summary` (id, task, status, agent, mode, mas, strategy, times, duration, tokens, LLM calls, subtasks, answer, error), `agents` (`name`, `initiator`, `active`), `edges` (`source`, `target`, `messages`, `delegations`, `kinds`), `links` (enabled topology links), `messages` (sequence diagram entries), `logs` (Observation rows). |
| `render_html(data, title=None, lang="en")` | The page as a string (inline CSS, SVG and vanilla JavaScript; nothing fetched), in `lang`. |
| `page_lang(lang)` | Normalises a language to `"en"` or `"zh"`; `ValueError` otherwise. |
| `LANGS`, `TITLES` | `("en", "zh")`; the default page titles per language. |
| `in_notebook()` | `True` in a Jupyter kernel (not in terminal IPython). |
| `field(row, key)` | `row[key]`, or `row[key + "_json"]` decoded. |
| `millis(value)` | An ISO timestamp as epoch milliseconds (UTC when no zone), or `None`. |
| `clip(value, limit=TEXT_LIMIT)` | Text for the page: strings as they are, other values as indented JSON, at most `limit` characters. |
| `TEXT_LIMIT` | `4000`: characters of one message / input / output kept in the page. |

The data is embedded as JSON that cannot end its `<script>` element early and is rendered with `textContent`, so
HTML in task text is shown, never executed.
