# Plugins & `register()`

A custom plugin is a pair of files, `<name>.conf.json` and `<name>.py`, mounted into the platform's plugin folder;
the Host Nodes sync it to the Agents. The `.py` **runs on the Agent**, so it is written against the platform's own
base classes (`from Controllers import Controller`, `from LLMs import LLM`, `from Embeddings import Embedding`,
`from Memory import ...`), not against this SDK. The classes in `agentlab.plugins` only describe the pair and
mount it.

| Scope | Needed for |
|---|---|
| `plugins:read` | `lab.plugins.list` |
| `plugins:mount` | `register`, `unregister`, `lab.plugins.mount` / `unmount` (system administrator only) |

## Kinds

| Class | `kind` | What it adds |
|---|---|---|
| `plugins.BaseAgent` | `base_agent` | A BaseAgent implementation (the `.py` is required) |
| `plugins.LLM` | `llm` | An LLM provider implementation |
| `plugins.Embedding` | `embedding` | An Embedding provider implementation |
| `plugins.Memory` | `memory` | A memory mechanism |
| `plugins.AgentConfig` | `agent` | An Agent configuration template |
| `plugins.Controller` | `controller` | A MAS controller (the `.py` must `from Controllers import Controller`, and `conf["class"]` must exist in it) |
| `plugins.Job` | `job` | An experiment job (`conf` needs `repo` and `entry`) |

MCP servers are not plugins (see [MCP servers](mcp.md)), and dataset adapters cannot be uploaded.

## Describe and register

Subclass one of the classes and set three class attributes:

| Attribute | Meaning |
|---|---|
| `name` | The plugin name (lower-case letters, digits and underscores) |
| `source` | Path of the `.py`. A relative path is resolved next to the file that defines the class (then the current folder). `None`: upload the conf only. |
| `conf` | dict written to `<name>.conf.json`; `name` is added automatically |

```python
from agentlab import plugins

class Vote(plugins.Controller):
    name = "vote"
    source = "vote.py"                    # next to this script
    conf = {"class": "Vote", "label": "Majority vote"}

print(Vote.files())                       # {"conf": ("vote.conf.json", b"..."), "code": ("vote.py", b"...")}; offline
Vote.register(lab)                        # mount it
Vote.register(lab, replace=True)          # controller / job: replace one of the same name
print(lab.plugins.list("controller"))
Vote.unregister(lab)
```

The `.py` (here `vote.py`) is the code the Agent runs, e.g.:

```python
from Controllers import Controller

class Vote(Controller):
    def select_agents(self, view):
        limit = min(int(self.params.get("max_agents", 3)), view["max_subtasks"])
        chosen = [item["name"] for item in view["candidates"]][:limit]
        return {"agents": chosen, "reason": f"first {len(chosen)} candidates"}
```

`register` returns `{"kind", "name", ...}`, plus `"baselines"` for controller, job and memory plugins.

## Plugins that become Baselines {#plugins-that-become-baselines}

A controller or job whose `conf` has a `baseline` object is listed as a mounted Baseline after mounting:

```python
class Vote(plugins.Controller):
    name = "vote"
    source = "vote.py"
    conf = {"class": "Vote", "label": "Majority vote",
            "baseline": {"datasets": ["GSM8K"], "run": {}}}
```

Unmounting is refused with `Conflict` (HTTP 409) once that Baseline has runs. LLM and Embedding plugins in use by
entries cannot be unmounted either; a `base_agent` plugin is removed only on the platform page.

## Low-level interface

```python
lab.plugins.list()                                 # {kind: [{"name", "label", "error", ...}]}
lab.plugins.list(kind="memory")
lab.plugins.mount("controller", {"conf": "vote.conf.json", "code": "vote.py"}, replace=False)
lab.plugins.unmount("controller", "vote")
```

In `mount`, each file is a path or `(filename, bytes)`.

Example script: [`08_plugins_register.py`](../examples/08-plugins-register.md) with `examples/plugins/sdk_example_vote.py`.
Reference: [agentlab.plugins](../reference/plugins.md).
