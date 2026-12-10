# agentlab.plugins

Classes that describe a custom plugin (`<name>.conf.json` + `<name>.py`) and mount it, plus `lab.plugins`.
See the [Plugins guide](../guides/plugins.md).

`KINDS` = `("base_agent", "llm", "embedding", "memory", "agent", "controller", "job")`.

## `Plugin`

Base class; use one of its subclasses. Class attributes:

| Attribute | Default | Meaning |
|---|---|---|
| `kind` | `None` | Set by the subclass (one of `KINDS`) |
| `name` | `None` | Plugin name; required |
| `source` | `None` | Path of the `.py`; relative paths are resolved next to the file defining the class, else from the current folder; `None`: conf only |
| `conf` | `{}` | Content of `<name>.conf.json` (`name` is added) |

| Class method | Description | Returns | Scope |
|---|---|---|---|
| `files()` | Build the files to upload, locally (no network). **Raises** `AgentLabError` when `kind` is not one of `KINDS` or `name` is not set; `OSError` when `source` cannot be read. | `{"conf": (filename, bytes), "code": (filename, bytes)}` (`code` only with a `source`) | none |
| `register(client, replace=False)` | Mount it: `client.plugins.mount(kind, files(), replace=replace)`. `replace=True` replaces a controller / job of the same name. | `{"kind", "name", ...}` (+ `"baselines"` for controller / job / memory) | `plugins:mount` |
| `unregister(client)` | Unmount it: `client.plugins.unmount(kind, name)`. `Conflict` when its Baseline has runs or the plugin is in use. | `None` | `plugins:mount` |

## Subclasses

| Class | `kind` |
|---|---|
| `BaseAgent` | `base_agent` |
| `LLM` | `llm` |
| `Embedding` | `embedding` |
| `Memory` | `memory` |
| `AgentConfig` | `agent` |
| `Controller` | `controller` |
| `Job` | `job` |

## `lab.plugins` {#lab-plugins}

`Plugins(client)`.

| Method | Description | Returns | Scope |
|---|---|---|---|
| `list(kind=None)` | Mounted plugins by kind, or of one kind. | `{kind: [{"name", "label", "error", ...}]}` | `plugins:read` |
| `mount(kind, files, replace=False)` | Upload and mount (`POST plugins/<kind>`, multipart). `files`: `{"conf": path or (filename, bytes), "code": ...}`. | `dict` | `plugins:mount` |
| `unmount(kind, name)` | `DELETE plugins/<kind>/<name>`. | `None` | `plugins:mount` |
