# Resources

Module `agentlab.resources`. Each resource object is created by `Client` and reached as an attribute
(`lab.llms`, …). See the [conventions](index.md#conventions) for keys, scopes and exceptions.

## Base classes {#base-classes}

`Resource(client)`: read access to the collection at `path`.

| Method | Description | Returns |
|---|---|---|
| `list(page_size=200, **filters)` | Every record; pages are fetched as needed; `filters` become query parameters. | `list[dict]` |
| `get(key)` | One record. | `dict` |

`WritableResource(Resource)`: adds writes.

| Method | Description | Returns |
|---|---|---|
| `create(from_file=None, **fields)` | `POST <path>` with the fields as JSON. `from_file`: a [JSON file](../config-files/index.md) (or dict) with the fields; the keywords win. | `dict` (the new record) |
| `update(key, from_file=None, **fields)` | `PATCH <path>/<key>`: only the fields given (in the file and as keywords) change. | `dict` |
| `delete(key)` | `DELETE <path>/<key>`. | `None` |

## LLMs and Embeddings {#llms-and-embeddings}

`lab.llms`: `LLMs(WritableResource)`, path `llms`. `lab.embeddings`: `Embeddings(WritableResource)`, path
`embeddings`. Key: id or name. Methods: `list`, `get`, `create`, `update`, `delete` (see base classes).

| | Fields |
|---|---|
| LLM | `provider`, `model_name`, `package`, `url`, `api_key` (write-only), `clear_api_key`, `thinking` (`True` / `False` / `None`), `temperature`, `max_tokens`, `cached_price`, `missed_price`, `output_price`, `currency`, `name`, `description` |
| Embedding | `name`, `provider`, `model_name`, `package`, `url`, `dims`, `params` (dict), `api_key` (write-only), `clear_api_key`, `description` |

Scope: `llms:read` for `list` / `get`; `llms:write` (system administrator) for `create` / `update` / `delete`.

## MCP servers and Judgers {#mcp-servers-and-judgers}

`lab.mcp`: `MCPServers(WritableResource)`, path `mcp`; fields `name`, `url`, `headers` (dict; only the names are
returned), `description`. Scope `mcp:read` / `mcp:write`.

`lab.judgers`: `Judgers(WritableResource)`, path `judgers`; fields `name`, `llm` (id or name),
`prompt_template` (placeholders `{task}` `{reference}` `{answer}` `{rubric}`), `description`. Scope
`judgers:read` / `judgers:write`.

Key: id or name. Methods: `list`, `get`, `create`, `update`, `delete`.

## Agents {#agents}

`lab.agents`: `Agents(Resource)`, path `agents`. Key: Agent name.

| Method | Description | Returns | Scope |
|---|---|---|---|
| `list(page_size=200, retired=False, **filters)` | Agents; `retired=True` includes retired ones. | `list[dict]` | `agents:read` |
| `get(key)` | One Agent. | `dict` | `agents:read` |
| `create(name=None, host=None, llm=None, base_agent=None, *, from_file=None, dry_run=False, **options)` | Create an Agent container on Host Node `host`, checked as the **新建 Agent** wizard checks it. `options`: `port`, `image`, `llm_api_key`, `base_agent_params` (dict), `template`, `config` (dict, merged into the configuration), `memory` (`{plugin, params, embedding}`), `mcp_servers` (list of names), `web_enabled`, `web_password`. `from_file`: a [JSON file](../config-files/index.md) with these fields (`name`, `host`, `llm`, `base_agent` included; the arguments win); `config`, `base_agent_params` and `memory` may be `.json` paths too. **Raises** `AgentLabError` when one of the four is given nowhere. | `{"agent", "command"}`; with `dry_run=True` the checked, masked configuration only | `agents:write` |
| `check(name=None, host=None, llm=None, base_agent=None, *, from_file=None, **options)` | `create(..., dry_run=True, ...)`: checks only. | `dict` | `agents:write` |
| `config(key, path=None)` | The active configuration (secrets masked) and its version. `path`: also write the configuration itself (`"config"`) to that JSON file, for `configure(key, path)`. | `dict` | `agents:read` |
| `configure(key, config, notes="")` | A new configuration version; masked secrets keep their values. Rebuilds the container. `config`: a dict or a JSON file. | `dict` | `agents:write` |
| `start(key)` / `stop(key)` / `restart(key)` | Lifecycle actions. | command `dict` | `agents:write` |
| `rebuild(key, image=None)` | Rebuild the container, optionally with another image. | command `dict` | `agents:write` |
| `unpause(key)` | Resume an Agent made paused by a reproduce import. | command `dict` | `agents:write` |
| `remove_container(key)` | Remove the container only (data folder and Agent record stay). | command `dict` | `agents:write` |
| `delete(key)` | Delete the Agent, its container and data. Refused while tasks are linked to it. | `None` | `agents:write` |

## Commands {#commands}

`lab.commands`: `Commands(client)`. A command is the `dict` that Agent actions return:
`{"kind", "id", "status", "done", ...}` (`kind` is `host` or `agent`).

| Method | Description | Returns | Scope |
|---|---|---|---|
| `get(command)` | The command's current state (`GET commands/<kind>/<id>`). | `dict` | `agents:read` |
| `wait(command, timeout=600, interval=3)` | Poll every `interval` seconds until `done`. **Raises** `AgentLabError` after `timeout` seconds. | last state `dict` | `agents:read` |

## Datasets {#datasets}

`lab.datasets`: `Datasets(Resource)`, path `datasets`. Key: numeric id.

| Method | Description | Returns | Scope |
|---|---|---|---|
| `list(page_size=200, **filters)` / `get(key)` | Datasets / one dataset. | `list[dict]` / `dict` | `datasets:read` |
| `items(key, split=None, page_size=500)` | The dataset's samples (`index`, `input`, `answer`, `choices`, `data`, …), optionally of one split. | `list[dict]` | `datasets:read` |
| `create(name, file=None, *, input_field="", answer_field="", split="test", **meta)` | A dataset and, optionally, its samples from a JSONL / JSON / CSV / TSV / Parquet / ZIP file (a path or `(filename, bytes)`; sent as multipart). `meta`: `task_type`, `answer_type`, `description`, `version`, `source`, `license`. | `dict` | `datasets:write` |
| `upload(key, file, *, mode="append", input_field="", answer_field="", split="test")` | More samples (`mode="append"`) or all new ones (`mode="replace"`). | `dict` | `datasets:write` |
| `update(key, **meta)` | Change metadata. | `dict` | `datasets:write` |
| `import_manifest(key)` | (Re)import from the dataset's `Datasets/` manifest on the platform; queued: the answer has `"queued"` and `import_status` `"running"`; follow with `get` until `import_status` is `"done"` or `"failed"` (`import_message` says why). | `dict` | `datasets:write` |
| `delete(key)` | Delete the dataset. | `None` | `datasets:write` |

## Baselines {#baselines}

`lab.baselines`: `Baselines(Resource)`, path `baselines`, read-only. Key: numeric id.

| Method | Returns | Scope |
|---|---|---|
| `list(page_size=200, **filters)` | `list[dict]` | `baselines:read` |
| `get(key)` | `dict` | `baselines:read` |

## Topologies {#topologies}

`lab.topologies`: `Topologies(Resource)`, path `topologies`. Key: numeric id. Agents are given by name (or id).

| Method | Description | Returns | Scope |
|---|---|---|---|
| `list(page_size=200, **filters)` / `get(key)` | Topologies / one topology. | `list[dict]` / `dict` | `topologies:read` |
| `create(name=None, topology=None, *, agents=None, coordinator=None, description=None, from_file=None)` | A new topology of type `topology` (default `decentralized`; `star`, `tree`, `chain`, `layered`, `dag`, `decentralized`, `fully_connected`, `ring`, `blackboard`, `custom_graph`, `dynamic`, `hybrid`). `from_file`: a JSON file with these fields; the arguments win. | `dict` | `topologies:write` |
| `update(key, from_file=None, **fields)` | `name`, `description`, `topology`, `status`, `coordinator`, `agents` (the members become exactly these); from a JSON file and / or keywords. | `dict` | `topologies:write` |
| `link(key, sources, targets, *, relation="peer", bidirectional=False, enabled=True)` | Links from every source to every target the topology type allows; `sources` / `targets`: a name or a list. | `{"created", "skipped", "rejected"}` | `topologies:write` |
| `set_link(key, link, enabled)` | Enable or disable link `link` (its id). | `dict` | `topologies:write` |
| `unlink(key, link)` | Delete link `link`. | `None` | `topologies:write` |
| `delete(key)` | Into the platform's recycle bin (restorable on the page). | `None` | `topologies:write` |

## Tasks {#tasks}

`lab.tasks`: `Tasks(Resource)`, path `tasks`. Key: task id.

| Method | Description | Returns | Scope |
|---|---|---|---|
| `list(page_size=200, roots=False, agent=None, status=None)` | Tasks; `roots=True` root tasks only; filter by Agent name and status. | `list[dict]` | `tasks:read` |
| `get(task_id)` | One task record. | `dict` | `tasks:read` |
| `submit(agent=None, task=None, *, mas=None, strategy=None, params=None, controller_params=None, from_file=None)` | Send `task` (text) to Agent `agent`: single mode, or collaborative through MAS `mas` (with `strategy`, `params`, `controller_params`). The record appears once the Agent reports it. `from_file`: a JSON file with these fields (the arguments win); `params` / `controller_params` may be `.json` paths. | `{"task_id", ...}` | `tasks:write` |
| `wait(task_id, timeout=900, interval=5)` | Poll until the task has ended (status not `running`, `pending`, `submitted`, `working`); `NotFound` while not yet reported is tolerated. **Raises** `AgentLabError` after `timeout`. | `dict` | `tasks:read` |
| `replay(task_id)` | The task page's replay data. **Raises** `AgentLabError` with `status` 502, `code` `"replay_unavailable"` when the Agent cannot provide it. | [`Replay`](replay.md) | `tasks:read` |
| `export(task_id, path=None)` | The task's tree (from its root) as a `.zip`, written to `path` (default `task-<first 8 chars>.zip`). | `str` (the path) | `experiments:export` |
| `import_package(file)` | Import a task package (path or `(filename, bytes)`) read-only with its replay. | `{"task_id", "notes"}` | `tasks:write` |
