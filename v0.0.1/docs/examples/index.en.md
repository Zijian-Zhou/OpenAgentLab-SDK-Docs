# Examples

Runnable example scripts, one per area. Each has its own page with what it shows, how to run it and its full source;
download a single script from its page, or [all of them as a zip](files/open-agentlab-examples-v0.0.1.zip)
(unpack it and run the scripts inside `examples/`).

## Conventions

- **Without `--apply` a script only reads.** With `--apply` it creates, changes and deletes; the temporary
  resources it creates are named `sdk-example-…` (plugins: `sdk_example_…`) and removed in a `finally` block.
  `09_experiments.py --keep` keeps its experiment for scripts 10 and 11.
- Connection comes from `AGENTLAB_URL`, `AGENTLAB_TOKEN` and `AGENTLAB_CA_BUNDLE`. Example-only variables:
  `AGENTLAB_ALLOW_INSECURE=1` (allow plain HTTP to another machine; not recommended) and
  `AGENTLAB_EXAMPLE_LLM_KEY` (the key used by `01` for its temporary LLM entry; default placeholder `sk-...`).
- Scripts never print or write tokens or keys.
- Steps that use LLM calls or Host Node resources (`03`, `07`, `09`, the reproduce import of `11`) are best run on
  a test platform.
- Every script has `--help`. Run from the downloaded files, install the SDK first ([Installation](../installation.md)); inside the SDK repository the scripts add `../src` to `sys.path` when it is not installed.

## Scripts

| Script | Shows | Scopes | Changes state |
|---|---|---|---|
| [`00_connect.py`](00-connect.md) | `Client()` (environment, `verify=`, HTTPS default, plain HTTP refused), `info`, `me`, low-level `get` / `paginate`, exception types | any valid token; `agents:read` | no |
| [`01_llms_embeddings.py`](01-llms-embeddings.md) | `llms` / `embeddings`: `list`, `get`, `create` (write-only key), `update` (PATCH, `clear_api_key`), `delete` | `llms:read`; `llms:write` | `--apply` |
| [`02_mcp_judgers.py`](02-mcp-judgers.md) | `mcp`, `judgers`: `list`, `get`, `create`, `update`, `delete` | `mcp:*`, `judgers:*`, `llms:read` | `--apply` |
| [`03_agents.py`](03-agents.md) | `agents`: `list(retired=)`, `get`, `config`, `check`, `create`, `configure`, `start` / `stop` / `restart`, `rebuild`, `remove_container`, `delete`; `commands.get` / `wait` | `agents:read`; `agents:write` | `--apply` (a container on a Host Node) |
| [`04_datasets.py`](04-datasets.md) | `datasets`: `list`, `get`, `items(split=)`, `create` with a file, `upload` (append / replace), `update`, `import_manifest`, `delete` | `datasets:read`; `datasets:write` | `--apply` |
| [`05_baselines.py`](05-baselines.md) | `baselines.list` / `get`; controller and job plugins from `plugins.list` | `baselines:read`, `plugins:read` | no |
| [`06_topologies.py`](06-topologies.md) | `topologies`: `list`, `get`, `create`, `link`, `set_link`, `unlink`, `update` (members), `delete` | `topologies:read`; `topologies:write` | `--apply` |
| [`07_tasks.py`](07-tasks.md) | `tasks`: `list(roots=, agent=, status=)`, `get`, `replay` (`--show` opens the HTML view), `submit` (single / `mas=`), `wait` | `tasks:read`; `tasks:write` | `--apply` (LLM calls) |
| [`08_plugins_register.py`](08-plugins-register.md) | `agentlab.plugins` classes, `files()`, `register(replace=)`, `unregister`; `plugins.list`. Plugin code: [`plugins/sdk_example_vote.py`](08-plugins-register.md) | `plugins:read`; `plugins:mount` | `--apply` |
| [`09_experiments.py`](09-experiments.md) | `experiments`: create, update, datasets / Baselines, `bind_scoring`, `baseline_config`, `configure_baseline`, `check` (`force` / `unify`), `runs`, `create_runs`, `start_runs`, `archive` / `unarchive`, `reuse`, `export_config` / `import_config`, `delete`; `runs`: `get`, `delete`, `pause`, `resume`, `cancel`, `retry_failed`, `rescore`, `wait` | `experiments:read`, `baselines:read`, `datasets:read`; `experiments:write` | `--apply` (LLM calls) |
| [`10_results_analysis.py`](10-results-analysis.md) | `experiments.results(as_dataframe=)`, `runs.items(...)`, `analyze` / `analysis` / `analyses`; every `agentlab.analysis` function. `--demo` runs offline | `experiments:read`, `results:read`; `experiments:write` | `--apply` (a saved analysis) |
| [`11_export_import.py`](11-export-import.md) | `experiments.export(replays=)`, `tasks.export`, `experiments.import_package` (`replay` / `reproduce`, `mount=`, `host=`), `tasks.import_package`, `agents.unpause` | `experiments:export`; `experiments:write`, `tasks:write`, `agents:write` | exports write local files; imports need `--apply` |

[`_common.py`](common.md) holds the shared helpers (connection, the `--apply` switch, printing).

## Running

```bash
cd examples
python 00_connect.py
python 10_results_analysis.py --demo                   # offline, no token needed
python 01_llms_embeddings.py                           # read-only
python 01_llms_embeddings.py --apply                   # creates sdk-example-llm etc., then deletes them
python 03_agents.py --host <host-node> --llm <llm-entry> --apply
python 06_topologies.py --coordinator Hub --members W1 W2 --apply
python 07_tasks.py --show                              # replay page of the latest root task (--task-id to choose)
python 07_tasks.py --agent <agent> --apply
python 09_experiments.py --dataset <dataset> --baseline <baseline> --entry-agent <agent> --apply --keep
python 10_results_analysis.py sdk-example-exp
python 11_export_import.py --experiment sdk-example-exp --out ./exports --apply
```

Script 11's reproduce import creates Agents and topologies on a Host Node, and imported task trees stay on the
platform: the SDK has no call to remove them all, so clean up on the platform pages as the printed notes say.
