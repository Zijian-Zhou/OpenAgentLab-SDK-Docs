# 资源

模块 `agentlab.resources`。各资源对象由 `Client` 创建，通过属性访问（`lab.llms` 等）。键、scope 与异常的约定见
[约定](index.md#conventions)。

## 基类 {#base-classes}

`Resource(client)`：对 `path` 下集合的只读访问。

| 方法 | 说明 | 返回值 |
|---|---|---|
| `list(page_size=200, **filters)` | 全部记录，按需逐页获取；`filters` 作为查询参数。 | `list[dict]` |
| `get(key)` | 一条记录。 | `dict` |

`WritableResource(Resource)`：增加写操作。

| 方法 | 说明 | 返回值 |
|---|---|---|
| `create(from_file=None, **fields)` | `POST <path>`，字段以 JSON 发送。`from_file`：包含字段的 [JSON 文件](../config-files/index.md)（或 dict），关键字参数优先。 | `dict`（新记录） |
| `update(key, from_file=None, **fields)` | `PATCH <path>/<key>`：只修改传入的字段（文件中的与关键字参数）。 | `dict` |
| `delete(key)` | `DELETE <path>/<key>`。 | `None` |

## LLM 与 Embedding {#llms-and-embeddings}

`lab.llms`：`LLMs(WritableResource)`，路径 `llms`。`lab.embeddings`：`Embeddings(WritableResource)`，路径
`embeddings`。键：id 或名称。方法：`list`、`get`、`create`、`update`、`delete`（见基类）。

| | 字段 |
|---|---|
| LLM | `provider`、`model_name`、`package`、`url`、`api_key`（只写）、`clear_api_key`、`thinking`（`True` / `False` / `None`）、`temperature`、`max_tokens`、`cached_price`、`missed_price`、`output_price`、`currency`、`name`、`description` |
| Embedding | `name`、`provider`、`model_name`、`package`、`url`、`dims`、`params`（字典）、`api_key`（只写）、`clear_api_key`、`description` |

scope：`list` / `get` 需要 `llms:read`；`create` / `update` / `delete` 需要 `llms:write`（系统管理员）。

## MCP 服务器与 Judger {#mcp-servers-and-judgers}

`lab.mcp`：`MCPServers(WritableResource)`，路径 `mcp`；字段 `name`、`url`、`headers`（字典；只返回名称）、
`description`。scope 为 `mcp:read` / `mcp:write`。

`lab.judgers`：`Judgers(WritableResource)`，路径 `judgers`；字段 `name`、`llm`（id 或名称）、`prompt_template`
（占位符 `{task}` `{reference}` `{answer}` `{rubric}`）、`description`。scope 为 `judgers:read` / `judgers:write`。

键：id 或名称。方法：`list`、`get`、`create`、`update`、`delete`。

## Agent {#agents}

`lab.agents`：`Agents(Resource)`，路径 `agents`。键：Agent 名称。

| 方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `list(page_size=200, retired=False, **filters)` | Agent 列表；`retired=True` 包含已退役的 Agent。 | `list[dict]` | `agents:read` |
| `get(key)` | 一个 Agent。 | `dict` | `agents:read` |
| `create(name=None, host=None, llm=None, base_agent=None, *, from_file=None, dry_run=False, **options)` | 在 Host Node `host` 上新建 Agent 容器，检查规则与「新建 Agent」向导相同。`options`：`port`、`image`、`llm_api_key`、`base_agent_params`（字典）、`template`、`config`（字典，合并进配置）、`memory`（`{plugin, params, embedding}`）、`mcp_servers`（名称列表）、`web_enabled`、`web_password`。`from_file`：包含这些字段的 [JSON 文件](../config-files/index.md)（含 `name`、`host`、`llm`、`base_agent`，参数优先）；`config`、`base_agent_params`、`memory` 也可为 `.json` 路径。四者有任一处都未给出时**抛出** `AgentLabError`。 | `{"agent", "command"}`；`dry_run=True` 时只返回检查后的掩码配置 | `agents:write` |
| `check(name=None, host=None, llm=None, base_agent=None, *, from_file=None, **options)` | 即 `create(..., dry_run=True, ...)`：只检查。 | `dict` | `agents:write` |
| `config(key, path=None)` | 当前生效的配置（密钥已掩码）及其版本。`path`：同时把配置本身（`"config"`）写入该 JSON 文件，供 `configure(key, path)` 使用。 | `dict` | `agents:read` |
| `configure(key, config, notes="")` | 新的配置版本；掩码的密钥保留原值。会重建容器。`config`：dict 或 JSON 文件。 | `dict` | `agents:write` |
| `start(key)` / `stop(key)` / `restart(key)` | 生命周期操作。 | 命令 `dict` | `agents:write` |
| `rebuild(key, image=None)` | 重建容器，可指定新镜像。 | 命令 `dict` | `agents:write` |
| `unpause(key)` | 恢复复现导入时处于暂停状态的 Agent。 | 命令 `dict` | `agents:write` |
| `remove_container(key)` | 只移除容器（保留数据目录与 Agent 记录）。 | 命令 `dict` | `agents:write` |
| `delete(key)` | 删除 Agent、容器及数据；存在关联任务时被拒绝。 | `None` | `agents:write` |

## 命令 {#commands}

`lab.commands`：`Commands(client)`。命令即 Agent 操作返回的 `dict`：`{"kind", "id", "status", "done", ...}`
（`kind` 为 `host` 或 `agent`）。

| 方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `get(command)` | 命令的当前状态（`GET commands/<kind>/<id>`）。 | `dict` | `agents:read` |
| `wait(command, timeout=600, interval=3)` | 每 `interval` 秒轮询一次，直到 `done`。超过 `timeout` 秒**抛出** `AgentLabError`。 | 最后状态 `dict` | `agents:read` |

## 数据集 {#datasets}

`lab.datasets`：`Datasets(Resource)`，路径 `datasets`。键：数字 id。

| 方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `list(page_size=200, **filters)` / `get(key)` | 数据集列表 / 一个数据集。 | `list[dict]` / `dict` | `datasets:read` |
| `items(key, split=None, page_size=500)` | 数据集的样本（`index`、`input`、`answer`、`choices`、`data` 等），可只取某个 split。 | `list[dict]` | `datasets:read` |
| `create(name, file=None, *, input_field="", answer_field="", split="test", **meta)` | 新建数据集，并可从 JSONL / JSON / CSV / TSV / Parquet / ZIP 文件（路径或 `(filename, bytes)`，以 multipart 发送）导入样本。`meta`：`task_type`、`answer_type`、`description`、`version`、`source`、`license`。 | `dict` | `datasets:write` |
| `upload(key, file, *, mode="append", input_field="", answer_field="", split="test")` | 追加样本（`mode="append"`）或全部替换（`mode="replace"`）。 | `dict` | `datasets:write` |
| `update(key, **meta)` | 修改元数据。 | `dict` | `datasets:write` |
| `import_manifest(key)` | 按平台 `Datasets/` 中的清单（重新）导入；排队执行：返回值带 `"queued"`，`import_status` 为 `"running"`；之后用 `get` 跟踪，直到 `import_status` 为 `"done"` 或 `"failed"`（原因见 `import_message`）。 | `dict` | `datasets:write` |
| `delete(key)` | 删除数据集。 | `None` | `datasets:write` |

## Baseline {#baselines}

`lab.baselines`：`Baselines(Resource)`，路径 `baselines`，只读。键：数字 id。

| 方法 | 返回值 | scope |
|---|---|---|
| `list(page_size=200, **filters)` | `list[dict]` | `baselines:read` |
| `get(key)` | `dict` | `baselines:read` |

## 拓扑 {#topologies}

`lab.topologies`：`Topologies(Resource)`，路径 `topologies`。键：数字 id。Agent 用名称（或 id）给出。

| 方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `list(page_size=200, **filters)` / `get(key)` | 拓扑列表 / 一个拓扑。 | `list[dict]` / `dict` | `topologies:read` |
| `create(name=None, topology=None, *, agents=None, coordinator=None, description=None, from_file=None)` | 新建类型为 `topology` 的拓扑（默认 `decentralized`；`star`、`tree`、`chain`、`layered`、`dag`、`decentralized`、`fully_connected`、`ring`、`blackboard`、`custom_graph`、`dynamic`、`hybrid`）。`from_file`：包含这些字段的 JSON 文件，参数优先。 | `dict` | `topologies:write` |
| `update(key, from_file=None, **fields)` | `name`、`description`、`topology`、`status`、`coordinator`、`agents`（成员替换为给定列表）；可来自 JSON 文件和 / 或关键字参数。 | `dict` | `topologies:write` |
| `link(key, sources, targets, *, relation="peer", bidirectional=False, enabled=True)` | 在每个源与每个目标之间建立拓扑类型允许的连接；`sources` / `targets` 为名称或名称列表。 | `{"created", "skipped", "rejected"}` | `topologies:write` |
| `set_link(key, link, enabled)` | 启用或停用连接 `link`（连接 id）。 | `dict` | `topologies:write` |
| `unlink(key, link)` | 删除连接 `link`。 | `None` | `topologies:write` |
| `delete(key)` | 移入平台回收站（可在页面恢复）。 | `None` | `topologies:write` |

## 任务 {#tasks}

`lab.tasks`：`Tasks(Resource)`，路径 `tasks`。键：任务 ID。

| 方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `list(page_size=200, roots=False, agent=None, status=None)` | 任务列表；`roots=True` 只列根任务；可按 Agent 名称与状态筛选。 | `list[dict]` | `tasks:read` |
| `get(task_id)` | 一条任务记录。 | `dict` | `tasks:read` |
| `submit(agent=None, task=None, *, mas=None, strategy=None, params=None, controller_params=None, from_file=None)` | 把 `task`（文本）发给 Agent `agent`：单 Agent 模式，或经 MAS `mas` 协同（带 `strategy`、`params`、`controller_params`）。任务记录在 Agent 上报后出现。`from_file`：包含这些字段的 JSON 文件（参数优先）；`params` / `controller_params` 也可为 `.json` 路径。 | `{"task_id", ...}` | `tasks:write` |
| `wait(task_id, timeout=900, interval=5)` | 轮询直至任务结束（状态不再是 `running`、`pending`、`submitted`、`working`）；尚未上报时的 `NotFound` 会被忽略。超过 `timeout` **抛出** `AgentLabError`。 | `dict` | `tasks:read` |
| `replay(task_id)` | 任务页的回放数据。Agent 无法提供时**抛出** `AgentLabError`，`status` 为 502，`code` 为 `"replay_unavailable"`。 | [`Replay`](replay.md) | `tasks:read` |
| `export(task_id, path=None)` | 将任务树（从根任务起）写成 `.zip`，路径为 `path`（默认 `task-<前 8 位>.zip`）。 | `str`（路径） | `experiments:export` |
| `import_package(file)` | 导入任务包（路径或 `(filename, bytes)`），以只读方式回放。 | `{"task_id", "notes"}` | `tasks:write` |
