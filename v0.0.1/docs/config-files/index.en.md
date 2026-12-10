# Configuration files

Wherever the SDK takes a configuration (a `dict`), a path to a JSON file works too. Keep configurations in files,
next to your scripts and under version control. Keys and passwords stay out of them: they come from environment variables.

Ready-made files for every case: [Configuration templates](templates.md) (copy or download).

## Where files are accepted

| Call | File argument | Other dict-valued options that may be `.json` paths |
|---|---|---|
| `lab.llms.create` / `update` | `from_file=` | — |
| `lab.embeddings.create` / `update` | `from_file=` | `params` |
| `lab.mcp.create` / `update` | `from_file=` | `headers` |
| `lab.judgers.create` / `update` | `from_file=` | — |
| `lab.agents.create` / `check` | `from_file=` | `config`, `base_agent_params`, `memory` |
| `lab.agents.configure(key, config)` | `config` | — |
| `lab.topologies.create` / `update` | `from_file=` | — |
| `lab.tasks.submit` | `from_file=` | `params`, `controller_params` |
| `lab.experiments.create` / `update` | `from_file=` (or `create("experiment.json")`) | — |
| `lab.experiments.configure_baseline` | `values=` | `params`, `controller_params` |
| `lab.experiments.check(..., values=)` | `values` | — |
| `lab.experiments.create_runs` | `from_file=` | `params`, `controller_params`, `memory_params`, `memory_security_config` |
| `lab.experiments.import_config(config)` | `config` | — |

For LLM, Embedding, MCP, Judger entries and experiments, `from_file` is also the first positional parameter
(after the key for `update`): `lab.llms.create("llm.json")`, `lab.llms.update("my-llm", "llm.json")`,
`lab.experiments.create("experiment.json")`. Elsewhere give it by name.

## Arguments win over the file

The file gives the fields; keyword arguments given in the call replace those of the same name. One file can serve
several records:

```python
lab.llms.create(from_file="llm.json")                                   # as in the file
lab.llms.create(from_file="llm.json", name="my-llm-cold", temperature=0)  # the same, two fields changed
lab.agents.create("Solver-2", from_file="agent.json", port=9302)         # name and port from the call
```

## File rules

- **UTF-8 JSON** (a byte-order mark is accepted). The top level is an object.
- **Comments:** keys named `"//"` (or starting with `//`) are dropped at every level. Use them to note what the file is for.
- **Environment variables:** `"${NAME}"` inside a string is replaced by the variable `NAME`, also inside longer
  strings (`"Bearer ${MCP_TOKEN}"`). An unset variable is an error, never an empty value. Write `$${` for a
  literal `${`. Only values read from files are expanded; dicts given in code are sent as they are.
- **Paths:** a `str` ending in `.json` is read as a file; a `pathlib.Path` (any `os.PathLike`) always is.
  A relative path *inside* a file (such as `"config": "agent-config.json"` in `agent.json`) is relative to that file.
- **Errors** (`AgentLabError`) name the file and the problem: not found, invalid JSON (with line and column),
  not an object, or a missing environment variable (with the key that uses it).

```json title="llm.json"
{
  "//": "Example LLM entry",
  "provider": "deepseek",
  "model_name": "deepseek-chat",
  "url": "https://api.deepseek.com/v1",
  "api_key": "${DEEPSEEK_API_KEY}"
}
```

=== "Bash"

    ```bash
    export DEEPSEEK_API_KEY=...        # set in the shell, not in the file
    ```

=== "PowerShell"

    ```powershell
    $env:DEEPSEEK_API_KEY = "..."      # set in the shell, not in the file
    ```

```python
lab.llms.create(from_file="llm.json")
```

!!! warning "Secrets"
    A file is easily committed or shared. Write keys, tokens and passwords as `${NAME}`. Configurations that the
    SDK saves (below) have their secrets masked by the platform. Sending a masked value back keeps the stored one.

## Save, edit, send back

Two calls write a configuration to a file. Their output can be read back as it is:

```python
lab.agents.config("Solver", path="solver.json")      # the Agent's whole configuration (secrets masked)
# ... edit solver.json ...
lab.agents.configure("Solver", "solver.json", notes="tuned")   # a new version; masked secrets keep their values

lab.experiments.export_config("demo", path="demo.json")        # 导出配置
lab.experiments.import_config("demo.json", name="demo-copy")   # 导入配置
```

## In your own code

`agentlab.configfile` is public:

| Function | Returns |
|---|---|
| `configfile.read(path)` | The file as a `dict`: comments dropped, `${NAME}` filled in. |
| `configfile.load(value)` | `value` itself for a `dict`, the file for a path, `{}` for `None`. |
| `configfile.is_file(value)` | Whether `value` names a JSON file. |

```python
from agentlab import configfile
settings = configfile.read("runs.json")
for limit in (20, 50, 100):
    lab.experiments.create_runs("demo", **{**settings, "limit": limit})
```
