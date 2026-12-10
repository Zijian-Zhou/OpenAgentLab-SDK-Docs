# 实验与运行

`lab.experiments` 对应平台的实验页面：选择数据集与 Baseline，配置每个 Baseline，检查配置，保存并启动运行。
`lab.runs` 控制单个运行。实验按 id 或名称定位，运行按数字 id 定位。

| scope | 用途 |
|---|---|
| `experiments:read` | `list`、`get`、`baseline_config`、`check()`（不带 decision）、`runs`、`export_config`、`lab.runs.get` / `wait` |
| `experiments:write` | 所有修改：`create`、`update`、`delete`、数据集 / Baseline / 评分绑定、`configure_baseline`、`check(decision=…)`、`create_runs`、`start_runs`、`archive`、`unarchive`、`reuse`、`import_config`、运行控制、`analyze`、`import_package`（实验管理员角色） |
| `results:read` | `results`、`analysis`、`analyses`、`lab.runs.items`（见[结果与分析](results.md)） |

!!! note "只读实验"
    已归档的实验，以及以回放模式导入的实验，拒绝修改并抛出 `Conflict`（HTTP 409，code 为 `archived` 或 `replay`）。

## 新建

```python
exp = lab.experiments.create("demo", description="EoT vs GoA", datasets=["GSM8K"], baselines=["EoT", "GoA"],
                             max_parallel_tasks=4)
lab.experiments.update("demo", description="EoT vs GoA on GSM8K")
lab.experiments.add_datasets("demo", "MATH")
lab.experiments.remove_datasets("demo", "MATH")
lab.experiments.add_baselines("demo", "MacNet")
lab.experiments.remove_baselines("demo", "MacNet")
lab.experiments.bind_scoring("demo", "GSM8K", ["exact"])   # 第一个为主方法；() 恢复默认
```

`create` / `update` 的字段：`name`、`description`、`mas`、`max_parallel_tasks`、`datasets`、`baselines`（名称或 id）。
可用的评分方法名称取决于平台与数据集。

## 配置 Baseline {#configure-baselines}

每个 Baseline 在实验内有自己的配置，与页面上的「配置」对话框一致。

```python
cfg = lab.experiments.baseline_config("demo", "EoT")   # {"configured", "values", "defaults", "summary", ...}
lab.experiments.configure_baseline("demo", "EoT", entry_agent="Hub", mas="team")              # PATCH
lab.experiments.configure_baseline("demo", "EoT", replace=True, entry_agent="Hub", mas="team",
                                   params={"max_depth": 1})                                   # PUT：整体替换
```

可配置的值包括 `mas`、`entry_agent`、`host`、`llm`（名称或 id）、`params`、`controller_params`、`prompts`、
`memory_scope` 等，取决于具体 Baseline。不带 `replace` 时只修改给出的值（基于已保存的配置或默认值）。

## 检查配置

只有配置检查通过后才能创建运行。

```python
state = lab.experiments.check("demo")        # {"missing", "differences", "run_block", ...}
lab.experiments.check("demo", decision="force")                                   # 保留差异
lab.experiments.check("demo", decision="unify", values={"params.max_depth": 1})  # 在所有配置中统一设置
```

## 保存并启动运行

```python
made = lab.experiments.create_runs("demo", baselines=["EoT", "GoA"], datasets=["GSM8K"],
                                   limit=20, seed=7, trials=1)
print(made["runs"], made["jobs"], made["messages"])
lab.experiments.start_runs("demo")           # 启动所有已保存的运行（及作业）
run = lab.runs.wait(made["runs"][0]["id"])   # 等到 completed / failed / cancelled
print(run["status"], run.get("metrics"))
```

- 给出 `baselines=[...]`：按 Baseline × 数据集每组创建一个运行，各按本实验中的配置；作业类 Baseline 保存为作业。
- 不给 `baselines`：按「新建运行」表单的字段创建一个运行：`entry_agent`、`mode`、`mas`、`strategy`、`params`、
  `trials`、`seed`、`limit`、`split`、`sampling`、`concurrency`、`timeout_seconds`、`judger`、`prompt_template` 等。
- `create_runs` 只保存运行；由 `start_runs`（或 `lab.runs.start(run_id)`）启动。配置检查未通过时，`create_runs`
  被拒绝并抛出 `Conflict`（code 为 `check_config`）。

## 控制运行

```python
lab.runs.get(run_id)                    # 运行及其指标
lab.runs.start(run_id)                  # 启动一个已保存的运行
lab.runs.pause(run_id); lab.runs.resume(run_id)
lab.runs.cancel(run_id)
lab.runs.retry_failed(run_id)           # 重新运行失败的样本
lab.runs.rescore(run_id)                # 重新评分
lab.runs.delete(run_id)                 # 删除从未启动的已保存运行
lab.experiments.runs("demo")            # 实验的全部运行
```

## 实验整体操作 {#whole-experiment}

```python
lab.experiments.archive("demo"); lab.experiments.unarchive("demo")
copy = lab.experiments.reuse("demo", name="demo-2")          # 复用：配置相同的新实验
config = lab.experiments.export_config("demo")               # 配置 JSON，不含结果
lab.experiments.import_config(config, name="demo-3")         # 由配置新建实验
lab.experiments.delete("demo-3")
```

结果与分析见[结果与分析](results.md)；带结果的完整实验包见[导出与导入](export-import.md)。

## 从文件读取

字段可以来自 JSON 文件，Key 取自环境变量（`"${NAME}"`）。模板：[`experiment.json`](../config-files/templates.md#experiment)、[`baseline-config.json`](../config-files/templates.md#baseline-config)、[`runs.json`](../config-files/templates.md#runs)。规则见[配置文件](../config-files/index.md)。

```python
lab.experiments.create("experiment.json")
lab.experiments.configure_baseline("demo", "EoT", values="baseline-config.json")
lab.experiments.create_runs("demo", from_file="runs.json")
```

示例脚本：[`09_experiments.py`](../examples/09-experiments.md)。参考：[实验与运行](../reference/experiments.md)。
