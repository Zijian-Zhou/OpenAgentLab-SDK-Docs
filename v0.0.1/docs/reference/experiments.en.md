# Experiments & Runs

Module `agentlab.experiments`. See the guides [Experiments & runs](../guides/experiments.md),
[Results & analysis](../guides/results.md) and [Export & import](../guides/export-import.md).

## `lab.experiments`

`Experiments(WritableResource)`, path `experiments`. Key: id or name. An archived or replay-mode experiment answers
every change with `Conflict`.

### Basics

| Method | Description | Returns | Scope |
|---|---|---|---|
| `list(page_size=200, **filters)` | Every experiment. | `list[dict]` | `experiments:read` |
| `get(key)` | One experiment. | `dict` | `experiments:read` |
| `create(name=None, from_file=None, **fields)` | Fields: `description`, `mas`, `max_parallel_tasks`, `datasets`, `baselines` (names or ids). `from_file`: a [JSON file](../config-files/index.md) with the fields, `name` included (`create("experiment.json")` too); the arguments win. | `dict` | `experiments:write` |
| `update(key, from_file=None, **fields)` | Only the fields given (in the file and as keywords) change. | `dict` | `experiments:write` |
| `delete(key)` | Delete the experiment. | `None` | `experiments:write` |

### What the experiment compares

| Method | Description | Returns | Scope |
|---|---|---|---|
| `add_datasets(key, *datasets)` / `remove_datasets(key, *datasets)` | Add / remove datasets (names or ids). | `dict` | `experiments:write` |
| `add_baselines(key, *baselines)` / `remove_baselines(key, *baselines)` | Add / remove Baselines. | `dict` | `experiments:write` |
| `bind_scoring(key, dataset, methods=())` | Scoring methods of one dataset; the first is the main one; none: back to the default. | `dict` | `experiments:write` |
| `baseline_config(key, baseline)` | A Baseline's configuration in this experiment. | `{"configured", "values", "defaults", "summary", ...}` | `experiments:read` |
| `configure_baseline(key, baseline, replace=False, values=None, **fields)` | Configure a Baseline as the page's **配置** dialog does (`mas`, `entry_agent`, `host`, `llm` by name or id, `params`, `controller_params`, `prompts`, `memory_scope`, …). `values`: a dict or a JSON file of them; keyword values win. `replace=True`: the whole configuration (PUT); else only the values given (PATCH over the saved configuration or the defaults). | `dict` | `experiments:write` |
| `check(key, decision=None, values=None)` | **检查配置** (check configuration). Without `decision`: the state (`missing`, `differences`, `run_block`, …; GET). `decision="force"` keeps the differences; `decision="unify"` with `values={param: value}` sets them in every configuration (POST); `values` may be a JSON file. | `dict` | `experiments:read` (GET) / `experiments:write` (POST) |

### Runs

| Method | Description | Returns | Scope |
|---|---|---|---|
| `runs(key)` | Every run of the experiment. | `list[dict]` | `experiments:read` |
| `create_runs(key, *, datasets=None, baselines=None, from_file=None, **settings)` | Saved runs. With `baselines`: one per Baseline × dataset, as configured in this experiment (job Baselines become saved jobs). Without: the **新建运行** form's fields (`entry_agent`, `mode`, `mas`, `strategy`, `params`, `trials`, `seed`, `limit`, `split`, `sampling`, `concurrency`, `timeout_seconds`, `judger`, `prompt_template`, …). `from_file`: a JSON file with these settings (`datasets` / `baselines` included); the arguments win. `Conflict` (code `check_config`) while the configuration check has not passed. | `{"runs", "jobs", "messages"}` | `experiments:write` |
| `start_runs(key)` | Start every saved run (and job). | `dict` | `experiments:write` |

### The experiment as a whole

| Method | Description | Returns | Scope |
|---|---|---|---|
| `archive(key)` / `unarchive(key)` | Archive / unarchive. | `dict` | `experiments:write` |
| `reuse(key, name=None)` | **复用**: a new experiment with this one's configuration. | `dict` | `experiments:write` |
| `export_config(key, path=None)` | **导出配置**: the configuration JSON (no results); `path`: also written to that file. | `dict` | `experiments:read` |
| `import_config(config, name=None)` | A new experiment from a configuration JSON (a dict or a file, e.g. from `export_config(key, path)`). | `dict` | `experiments:write` |
| `export(key, path=None, replays=True)` | **导出实验**: the whole experiment as one `.zip`, written to `path` (default `experiment-<key>.zip`). `replays=False`: task replays are not fetched from the Agents. | `str` (the path) | `experiments:export` |
| `import_package(file, mode="replay", name=None, mount=False, host=None)` | **导入实验包** (path or `(filename, bytes)`). `mode="replay"`: read-only, Agents as records, `mount=True` also mounts its plugins. `mode="reproduce"`: plugins, topologies and Agents made here (containers on Host Node `host`, paused). | experiment `dict` with `"notes"` | `experiments:write` |

### Results

| Method | Description | Returns | Scope |
|---|---|---|---|
| `results(key, as_dataframe=False)` | One row per run: `id`, `status`, `dataset`, `split`, `baseline`, `entry_agent`, `mode`, `strategy`, `trials`, `seed`, `limit`, `judger`, `started_at`, `ended_at` and the metrics flattened (`accuracy`, `tokens.total`, …). `as_dataframe=True` needs pandas (else `AgentLabError`). | `list[dict]` or `pandas.DataFrame` | `results:read` |
| `analysis(key, analysis_id=None)` | A saved analysis; the latest without `analysis_id`. | `{"id", "runs", "data"}` | `results:read` |
| `analyses(key)` | Every saved analysis. | `list[dict]` | `results:read` |
| `analyze(key)` | **分析实验** (the experiment completed): a new saved analysis. | `dict` | `experiments:write` |

## `lab.runs`

`Runs(client)`. Key: numeric run id.

| Method | Description | Returns | Scope |
|---|---|---|---|
| `get(run_id)` | One run with its metrics. | `dict` | `experiments:read` |
| `items(run_id, status=None, trial=None, as_dataframe=False, page_size=500)` | Every sample of the run (`prediction`, `gold_answer`, `score`, `usage`, `collab`, …), optionally filtered. | `list[dict]` or `pandas.DataFrame` | `results:read` |
| `start(run_id)` | Start a saved run. | `dict` | `experiments:write` |
| `pause(run_id)` / `resume(run_id)` / `cancel(run_id)` | Run controls. | `dict` | `experiments:write` |
| `retry_failed(run_id)` | Run the failed samples again. | `dict` | `experiments:write` |
| `rescore(run_id)` | Grade again. | `dict` | `experiments:write` |
| `delete(run_id)` | Delete a saved run that never started (`POST runs/<id>/delete`). | `None` | `experiments:write` |
| `wait(run_id, timeout=86400, interval=15)` | Poll until the run has ended (`completed` / `failed` / `cancelled`). **Raises** `AgentLabError` after `timeout`. | `dict` (with metrics) | `experiments:read` |

## Module helpers

| Name | Description |
|---|---|
| `ENDED` | `("completed", "failed", "cancelled")`: the statuses `Runs.wait` stops at |
| `flat(value, prefix="")` | `{"a": {"b": 1}}` → `{"a.b": 1}` (lists stay as they are) |
| `as_frame(rows)` | `pandas.DataFrame(rows)`; `AgentLabError` without pandas |
