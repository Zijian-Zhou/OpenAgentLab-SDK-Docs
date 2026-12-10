# Tasks & replay

`lab.tasks` sends tasks to Agents, follows them and shows what happened. A task is addressed by its **task id**
(a UUID string).

| Scope | Needed for |
|---|---|
| `tasks:read` | `list`, `get`, `wait`, `replay` |
| `tasks:write` | `submit`, `import_package` (experiment manager role) |
| `experiments:export` | `export` |

## List and get

```python
roots = lab.tasks.list(roots=True)                 # root tasks only
mine = lab.tasks.list(agent="Solver", status="running")
task = lab.tasks.get(roots[0]["id"])
```

## Submit and wait

`submit` sends a task through the same path as experiment samples, to an entry Agent. Without `mas` the Agent
works alone (*single* mode); with `mas` (a topology name) it hands the task to that MAS (*collaborative* mode).

```python
sent = lab.tasks.submit("Solver", "What is 17 * 23?")
done = lab.tasks.wait(sent["task_id"], timeout=900, interval=5)
print(done["status"], done["conclusion"])

lab.tasks.submit("Hub", "Plan a three-step study", mas="team", strategy="debate",
                 params={"max_depth": 1}, controller_params={})
```

The task record appears once the Agent reports it; `wait` tolerates the first `NotFound` answers and returns the
record when its status is no longer `running`, `pending`, `submitted` or `working`.

## Replay data

`replay(task_id)` returns the data of the task page's replay, as a `Replay` object. The platform asks the task's
Agent for it (helpers' traces included); for an imported task it uses the replay stored in the package.

```python
replay = lab.tasks.replay(task_id)
print(replay)                                   # <Replay task='…' observations=42>
print(replay["task"]["status"], len(replay["observations"]))
print(replay.task, replay.observations[:1])     # convenience properties
data = replay.data                              # the JSON as received (also dict(replay))
```

The JSON has the keys `agent`, `task`, `observations`, `tasks`, `topology`, `usage`, `links`, `sample`.

!!! warning "Replay not available"
    When the Agent cannot provide the data (offline, its database cleared, an imported subtask whose package only
    holds the root's replay …), `replay` raises `AgentLabError` with `status` 502 and `code`
    `"replay_unavailable"`; `message` is the same hint the task page shows.

## Visualise with `show()` {#visualise-with-show}

```python
path = replay.show()                         # writes one HTML file (temp folder) and opens it in the browser
path = replay.show("task.html", open_browser=False)   # just write the file
path = replay.show(lang="zh")                # the page in Chinese (default lang="en")
html = replay.to_html(title="My task")       # the page as a string
path = replay.save("task.html", lang="zh")   # write it, return the absolute path
model = replay.model()                       # what the page draws: summary, agents, edges, links, messages, logs
```

In Jupyter, `show()` displays the page inline (and also writes it when `path` is given); the `Replay` object itself
displays inline too.

The page is in English by default; `lang="zh"` (also `"zh-CN"`) gives Chinese, and any other value raises
`ValueError`. Whatever the starting language, an **EN / 中文** switch at the top of the page changes all of its UI
text in place; the task data (task text, messages, Observations) is shown as recorded.

The page is self-contained (inline CSS, SVG and JavaScript; nothing is fetched from the network) and has:

- **Summary**: task, status, duration, tokens, final answer.
- **Topology**: the Agents as nodes; who delegated to or sent messages to whom, with counts; links configured in
  the topology but unused are dashed.
- **Message flow**: a sequence diagram in time order; requests, replies and failures in different colours; click an
  arrow (or press Enter) for its content; long content is truncated.
- **Logs**: the Observations as a table filterable by Agent, event type, status and keyword; rows expand to their
  input, output and error.

All content is embedded as JSON and rendered with `textContent`, so HTML inside task text is never executed.

## Export and import

`export(task_id, path=None)` writes the task's whole tree (from its root) as a `.zip`; `import_package(file)`
imports such a package read-only with its replay. See [Export & import](export-import.md#tasks).

## From a file

The fields can come from a JSON file; keys come from environment variables (`"${NAME}"`). Templates: [`task.json`](../config-files/templates.md#task). Rules: [Configuration files](../config-files/index.md).

```python
lab.tasks.submit(from_file="task.json")
```

Example script: [`07_tasks.py`](../examples/07-tasks.md) (`--show` opens a replay). Reference: [Resources](../reference/resources.md#tasks),
[agentlab.replay](../reference/replay.md).
