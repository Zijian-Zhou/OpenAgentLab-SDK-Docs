# Export & import

Experiments and tasks can be exported as `.zip` packages and imported on the same or another platform, to look at
the results read-only (**replay**) or to run the experiment again (**reproduce**).

| Scope | Needed for |
|---|---|
| `experiments:export` | `lab.experiments.export`, `lab.tasks.export` |
| `experiments:write` | `lab.experiments.import_package` (a reproduce import also creates Agents; the example scripts use a token with `agents:write` for it) |
| `tasks:write` | `lab.tasks.import_package` |
| `agents:write` | `lab.agents.configure` / `unpause` after a reproduce import |

## Export

```python
path = lab.experiments.export("demo")                    # experiment-demo.zip in the current folder
path = lab.experiments.export("demo", "demo.zip", replays=False)   # do not ask the Agents for task replays (faster)
path = lab.tasks.export(task_id, "task.zip")             # default name task-<first 8 chars of the id>.zip
```

An experiment package holds the configuration, datasets (metadata, plus samples for uploaded datasets),
Baselines and their configuration in this experiment, the Agents (configuration **without** keys and passwords),
topologies, LLM / Embedding / Judger / MCP entries (no keys; MCP header names only), runs, samples, task trees,
Observations, task replays, analyses and the source files of non-built-in plugins. `manifest.json` records every
file's sha256 and size; replays that could not be fetched are listed there too.

A task package has the same layout for one task tree (exporting a subtask exports its root's whole tree).

## Import

```python
exp = lab.experiments.import_package("demo.zip", mode="replay")                       # read-only
exp = lab.experiments.import_package("demo.zip", mode="replay", name="demo-copy", mount=True)
exp = lab.experiments.import_package("demo.zip", mode="reproduce", host="host-1")     # run again
print(exp["notes"])
```

`file` is a path or `(filename, bytes)`. The platform first checks every file against the manifest's sha256 and
refuses a modified package. Every imported record gets a new id; the original ids are kept in `imported_from` (or
`metadata.imported` for tasks), so the same package can be imported again.

=== "Replay mode"

    - The experiment is **read-only**: its results, tasks, Observations and replays are as exported.
    - Its Agents appear as read-only imported records (they do not take local Agent names).
    - `mount=True` also mounts the package's plugins.
    - Allowed: view, export, reuse, archive, delete. Other changes raise `Conflict` with code `replay`.

=== "Reproduce mode"

    - Plugins are mounted; topologies and entries are created (without keys).
    - Agents are created on the Host Node `host` and **paused** right away; clashing names get a suffix (`-2`,
      `-3`, …) and references in topologies and configurations follow.
    - Packages carry no keys. The missing keys are listed in `notes`; fill them in, then either:

    ```python
    cfg = lab.agents.config("Hub-2")["config"]
    cfg["llm"]["sk"] = "sk-..."
    lab.agents.configure("Hub-2", cfg)                      # rebuilt and running
    # or resume as it is:
    lab.commands.wait(lab.agents.unpause("Hub-2"))
    ```

## Tasks {#tasks}

```python
task_zip = lab.tasks.export(task_id, "task.zip")
imported = lab.tasks.import_package("task.zip")         # {"task_id", "notes"}
lab.tasks.replay(imported["task_id"]).show()            # the replay stored in the package
```

An imported task tree is read-only. Version 0.0.1 of the SDK has no call to delete imported task trees or the Agents
and topologies a reproduce import created: remove them on the platform pages (Agents also with
`lab.agents.delete`).

## Configuration only

`lab.experiments.export_config(key)` / `import_config(config, name=None)` copy an experiment's configuration JSON
without results, see [Experiments & runs](experiments.md#whole-experiment).

Example script: [`11_export_import.py`](../examples/11-export-import.md). Reference: [Experiments & Runs](../reference/experiments.md),
[Resources](../reference/resources.md#tasks).
