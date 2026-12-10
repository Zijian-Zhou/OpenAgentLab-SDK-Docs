# 实验与运行

模块 `agentlab.experiments`。参见指南[实验与运行](../guides/experiments.md)、[结果与分析](../guides/results.md)与
[导出与导入](../guides/export-import.md)。

## `lab.experiments`

`Experiments(WritableResource)`，路径 `experiments`。键：id 或名称。已归档或回放模式的实验对所有修改返回 `Conflict`。

### 基本操作

| 方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `list(page_size=200, **filters)` | 全部实验。 | `list[dict]` | `experiments:read` |
| `get(key)` | 一个实验。 | `dict` | `experiments:read` |
| `create(name=None, from_file=None, **fields)` | 字段：`description`、`mas`、`max_parallel_tasks`、`datasets`、`baselines`（名称或 id）。`from_file`：包含字段（含 `name`）的 [JSON 文件](../config-files/index.md)（也可写 `create("experiment.json")`），参数优先。 | `dict` | `experiments:write` |
| `update(key, from_file=None, **fields)` | 只修改传入的字段（文件中的与关键字参数）。 | `dict` | `experiments:write` |
| `delete(key)` | 删除实验。 | `None` | `experiments:write` |

### 实验比较的内容

| 方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `add_datasets(key, *datasets)` / `remove_datasets(key, *datasets)` | 增加 / 移除数据集（名称或 id）。 | `dict` | `experiments:write` |
| `add_baselines(key, *baselines)` / `remove_baselines(key, *baselines)` | 增加 / 移除 Baseline。 | `dict` | `experiments:write` |
| `bind_scoring(key, dataset, methods=())` | 某个数据集的评分方法；第一个为主方法；为空时恢复默认。 | `dict` | `experiments:write` |
| `baseline_config(key, baseline)` | Baseline 在本实验中的配置。 | `{"configured", "values", "defaults", "summary", ...}` | `experiments:read` |
| `configure_baseline(key, baseline, replace=False, values=None, **fields)` | 与页面「配置」对话框相同地配置 Baseline（`mas`、`entry_agent`、`host`、`llm` 可用名称或 id，`params`、`controller_params`、`prompts`、`memory_scope` 等）。`values`：配置值的 dict 或 JSON 文件，关键字参数优先。`replace=True`：整体替换（PUT）；否则只改给出的值（PATCH，基于已保存的配置或默认值）。 | `dict` | `experiments:write` |
| `check(key, decision=None, values=None)` | 「检查配置」。不带 `decision`：返回状态（`missing`、`differences`、`run_block` 等；GET）。`decision="force"` 保留差异；`decision="unify"` 配合 `values={参数: 值}` 在所有配置中统一设置（POST）；`values` 也可为 JSON 文件。 | `dict` | `experiments:read`（GET）/ `experiments:write`（POST） |

### 运行

| 方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `runs(key)` | 实验的全部运行。 | `list[dict]` | `experiments:read` |
| `create_runs(key, *, datasets=None, baselines=None, from_file=None, **settings)` | 保存运行。给出 `baselines`：按 Baseline × 数据集各建一个，按本实验中的配置（作业类 Baseline 保存为作业）。不给：使用「新建运行」表单的字段（`entry_agent`、`mode`、`mas`、`strategy`、`params`、`trials`、`seed`、`limit`、`split`、`sampling`、`concurrency`、`timeout_seconds`、`judger`、`prompt_template` 等）。`from_file`：包含这些设置（含 `datasets` / `baselines`）的 JSON 文件，参数优先。配置检查未通过时抛出 `Conflict`（code 为 `check_config`）。 | `{"runs", "jobs", "messages"}` | `experiments:write` |
| `start_runs(key)` | 启动所有已保存的运行（及作业）。 | `dict` | `experiments:write` |

### 实验整体

| 方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `archive(key)` / `unarchive(key)` | 归档 / 取消归档。 | `dict` | `experiments:write` |
| `reuse(key, name=None)` | 「复用」：以本实验的配置新建实验。 | `dict` | `experiments:write` |
| `export_config(key, path=None)` | 「导出配置」：配置 JSON（不含结果）；给出 `path` 时同时写入该文件。 | `dict` | `experiments:read` |
| `import_config(config, name=None)` | 由配置 JSON（dict 或文件，如 `export_config(key, path)` 写出的文件）新建实验。 | `dict` | `experiments:write` |
| `export(key, path=None, replays=True)` | 「导出实验」：整个实验写成一个 `.zip`，路径为 `path`（默认 `experiment-<key>.zip`）。`replays=False`：不向 Agent 获取任务回放。 | `str`（路径） | `experiments:export` |
| `import_package(file, mode="replay", name=None, mount=False, host=None)` | 「导入实验包」（路径或 `(filename, bytes)`）。`mode="replay"`：只读，Agent 为导入记录，`mount=True` 同时挂载插件。`mode="reproduce"`：在本平台新建插件、拓扑与 Agent（容器建在 Host Node `host` 上并暂停）。 | 带 `"notes"` 的实验 `dict` | `experiments:write` |

### 结果

| 方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `results(key, as_dataframe=False)` | 每个运行一行：`id`、`status`、`dataset`、`split`、`baseline`、`entry_agent`、`mode`、`strategy`、`trials`、`seed`、`limit`、`judger`、`started_at`、`ended_at` 以及扁平化的指标（`accuracy`、`tokens.total` 等）。`as_dataframe=True` 需要 pandas（否则抛出 `AgentLabError`）。 | `list[dict]` 或 `pandas.DataFrame` | `results:read` |
| `analysis(key, analysis_id=None)` | 一次保存的分析；不给 `analysis_id` 时为最新一次。 | `{"id", "runs", "data"}` | `results:read` |
| `analyses(key)` | 全部保存的分析。 | `list[dict]` | `results:read` |
| `analyze(key)` | 「分析实验」（实验须已完成）：新建一次保存的分析。 | `dict` | `experiments:write` |

## `lab.runs`

`Runs(client)`。键：数字运行 id。

| 方法 | 说明 | 返回值 | scope |
|---|---|---|---|
| `get(run_id)` | 运行及其指标。 | `dict` | `experiments:read` |
| `items(run_id, status=None, trial=None, as_dataframe=False, page_size=500)` | 运行的全部样本（`prediction`、`gold_answer`、`score`、`usage`、`collab` 等），可筛选。 | `list[dict]` 或 `pandas.DataFrame` | `results:read` |
| `start(run_id)` | 启动一个已保存的运行。 | `dict` | `experiments:write` |
| `pause(run_id)` / `resume(run_id)` / `cancel(run_id)` | 运行控制。 | `dict` | `experiments:write` |
| `retry_failed(run_id)` | 重新运行失败的样本。 | `dict` | `experiments:write` |
| `rescore(run_id)` | 重新评分。 | `dict` | `experiments:write` |
| `delete(run_id)` | 删除从未启动的已保存运行（`POST runs/<id>/delete`）。 | `None` | `experiments:write` |
| `wait(run_id, timeout=86400, interval=15)` | 轮询直至运行结束（`completed` / `failed` / `cancelled`）。超过 `timeout` **抛出** `AgentLabError`。 | `dict`（含指标） | `experiments:read` |

## 模块辅助对象

| 名称 | 说明 |
|---|---|
| `ENDED` | `("completed", "failed", "cancelled")`：`Runs.wait` 停止等待的状态 |
| `flat(value, prefix="")` | `{"a": {"b": 1}}` → `{"a.b": 1}`（列表保持不变） |
| `as_frame(rows)` | `pandas.DataFrame(rows)`；未安装 pandas 时抛出 `AgentLabError` |
