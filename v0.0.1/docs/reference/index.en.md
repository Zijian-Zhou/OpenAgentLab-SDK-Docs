# API reference

Everything public in `open-agentlab` 0.0.1, written from the source. Records are plain `dict`s as the platform
returns them; the tables name the fields the SDK itself relies on.

## Package layout

| Name | What it is |
|---|---|
| `agentlab.Client` | The entry point: connection, low-level calls and the resource attributes. [Client](client.md) |
| `lab.llms`, `lab.embeddings`, `lab.mcp`, `lab.judgers`, `lab.agents`, `lab.commands`, `lab.datasets`, `lab.baselines`, `lab.topologies`, `lab.tasks` | Resource objects (`agentlab.resources`). [Resources](resources.md) |
| `lab.plugins`, `agentlab.plugins` | Plugin mounting and the plugin description classes. [agentlab.plugins](plugins.md) |
| `lab.experiments`, `lab.runs` | Experiments and runs (`agentlab.experiments`). [Experiments & Runs](experiments.md) |
| `agentlab.analysis` | Local statistics on result rows and samples. [agentlab.analysis](analysis.md) |
| `agentlab.configfile` | Configuration from JSON files (comments, `${NAME}` from the environment). [Configuration files](../config-files/index.md) |
| `agentlab.replay` | `Replay` and the offline replay page. [agentlab.replay](replay.md) |
| `agentlab.AgentLabError` and subclasses | Exceptions. [Errors](../errors.md) |
| `agentlab.__version__` | `"0.0.1"` |

`agentlab.__all__` = `Client`, `AgentLabError`, `AuthenticationError`, `Conflict`, `IncompatiblePlatform`,
`NotFound`, `PermissionDenied`, `ValidationError`, `analysis`, `plugins`, `replay`, `__version__`.

## Conventions {#conventions}

- **Scope**: the API token scope the platform requires for the call. Write calls may also require a role
  (experiment manager or system administrator); see [Authentication & scopes](../authentication.md).
- **Raises**: every method that contacts the platform may raise the exceptions of [Errors](../errors.md):
  `ValidationError` (400), `AuthenticationError` (401), `PermissionDenied` (403), `NotFound` (404),
  `Conflict` (409), `AgentLabError` (other statuses, network errors). Only additional cases are listed.
- **Key**: how a record is addressed: id or name (LLMs, Embeddings, MCP servers, Judgers, experiments), name
  (Agents), numeric id (datasets, Baselines, topologies, runs) or task id (tasks).
- **Paths** in the tables are relative to `/api/sdk/v1/`.
