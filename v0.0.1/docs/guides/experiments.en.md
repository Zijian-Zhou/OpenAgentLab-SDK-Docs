# Experiments & runs

`lab.experiments` follows the platform's experiment pages: choose datasets and Baselines, configure each Baseline,
check the configuration, save runs and start them. `lab.runs` controls single runs. An experiment is addressed by
id or name, a run by its numeric id.

| Scope | Needed for |
|---|---|
| `experiments:read` | `list`, `get`, `baseline_config`, `check()` (without a decision), `runs`, `export_config`, `lab.runs.get` / `wait` |
| `experiments:write` | every change: `create`, `update`, `delete`, datasets / Baselines / scoring, `configure_baseline`, `check(decision=…)`, `create_runs`, `start_runs`, `archive`, `unarchive`, `reuse`, `import_config`, run controls, `analyze`, `import_package` (experiment manager role) |
| `results:read` | `results`, `analysis`, `analyses`, `lab.runs.items` (see [Results & analysis](results.md)) |

!!! note "Read-only experiments"
    An archived experiment, or one imported in replay mode, refuses changes with `Conflict` (HTTP 409; code
    `archived` or `replay`).

## Create

```python
exp = lab.experiments.create("demo", description="EoT vs GoA", datasets=["GSM8K"], baselines=["EoT", "GoA"],
                             max_parallel_tasks=4)
lab.experiments.update("demo", description="EoT vs GoA on GSM8K")
lab.experiments.add_datasets("demo", "MATH")
lab.experiments.remove_datasets("demo", "MATH")
lab.experiments.add_baselines("demo", "MacNet")
lab.experiments.remove_baselines("demo", "MacNet")
lab.experiments.bind_scoring("demo", "GSM8K", ["exact"])   # first = main method; () = back to default
```

Fields of `create` / `update`: `name`, `description`, `mas`, `max_parallel_tasks`, `datasets`, `baselines`
(names or ids). The available scoring method names depend on the platform and dataset.

## Configure Baselines {#configure-baselines}

Each Baseline has its own configuration inside the experiment, as in the page's **配置** (configure) dialog.

```python
cfg = lab.experiments.baseline_config("demo", "EoT")   # {"configured", "values", "defaults", "summary", ...}
lab.experiments.configure_baseline("demo", "EoT", entry_agent="Hub", mas="team")              # PATCH
lab.experiments.configure_baseline("demo", "EoT", replace=True, entry_agent="Hub", mas="team",
                                   params={"max_depth": 1})                                   # PUT: whole config
```

Values include `mas`, `entry_agent`, `host`, `llm` (by name or id), `params`, `controller_params`, `prompts`,
`memory_scope` and more, depending on the Baseline. Without `replace`, only the values given change (over the saved
configuration or the defaults).

## Check the configuration

Runs can only be created once the configuration check passes.

```python
state = lab.experiments.check("demo")        # {"missing", "differences", "run_block", ...}
lab.experiments.check("demo", decision="force")                                   # keep the differences
lab.experiments.check("demo", decision="unify", values={"params.max_depth": 1})  # set them everywhere
```

## Save and start runs

```python
made = lab.experiments.create_runs("demo", baselines=["EoT", "GoA"], datasets=["GSM8K"],
                                   limit=20, seed=7, trials=1)
print(made["runs"], made["jobs"], made["messages"])
lab.experiments.start_runs("demo")           # every saved run (and job)
run = lab.runs.wait(made["runs"][0]["id"])   # until completed / failed / cancelled
print(run["status"], run.get("metrics"))
```

- With `baselines=[...]`: one run per Baseline × dataset, each as configured in this experiment; job Baselines
  become saved jobs.
- Without `baselines`: one run from the **新建运行** (new run) form's fields: `entry_agent`, `mode`, `mas`,
  `strategy`, `params`, `trials`, `seed`, `limit`, `split`, `sampling`, `concurrency`, `timeout_seconds`, `judger`,
  `prompt_template`, …
- `create_runs` only saves runs; `start_runs` (or `lab.runs.start(run_id)`) starts them. When the check has not
  passed, `create_runs` is refused with `Conflict` (code `check_config`).

## Control runs

```python
lab.runs.get(run_id)                    # the run and its metrics
lab.runs.start(run_id)                  # a saved run
lab.runs.pause(run_id); lab.runs.resume(run_id)
lab.runs.cancel(run_id)
lab.runs.retry_failed(run_id)           # run the failed samples again
lab.runs.rescore(run_id)                # grade again
lab.runs.delete(run_id)                 # a saved run that never started
lab.experiments.runs("demo")            # every run of the experiment
```

## Whole experiment {#whole-experiment}

```python
lab.experiments.archive("demo"); lab.experiments.unarchive("demo")
copy = lab.experiments.reuse("demo", name="demo-2")          # 复用: a new experiment, same configuration
config = lab.experiments.export_config("demo")               # configuration JSON, no results
lab.experiments.import_config(config, name="demo-3")         # a new experiment from it
lab.experiments.delete("demo-3")
```

Results and analysis: [Results & analysis](results.md). Packages with results: [Export & import](export-import.md).

## From a file

The fields can come from a JSON file; keys come from environment variables (`"${NAME}"`). Templates: [`experiment.json`](../config-files/templates.md#experiment), [`baseline-config.json`](../config-files/templates.md#baseline-config), [`runs.json`](../config-files/templates.md#runs). Rules: [Configuration files](../config-files/index.md).

```python
lab.experiments.create("experiment.json")
lab.experiments.configure_baseline("demo", "EoT", values="baseline-config.json")
lab.experiments.create_runs("demo", from_file="runs.json")
```

Example script: [`09_experiments.py`](../examples/09-experiments.md). Reference: [Experiments & Runs](../reference/experiments.md).
