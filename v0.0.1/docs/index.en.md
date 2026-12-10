# open-agentlab

**open-agentlab** is the Python SDK of AgentLab, an Internet of Agents testbed. The package is installed as
`open-agentlab` and imported as `agentlab`. Through the platform's SDK API (`/api/sdk/v1/`) it lets you, from
Python:

- manage Agents, LLM and Embedding entries, MCP servers, LLM Judgers, datasets, Baselines and MAS topologies;
- submit tasks to Agents (single or collaborative) and view a task's replay as an offline HTML page;
- mount custom plugins (controllers, jobs, memory, LLM / Embedding implementations, BaseAgents, Agent templates);
- create, configure, check and run experiments, then fetch flat result tables and analyse them;
- export experiments and tasks as packages and import them elsewhere, read-only (replay) or to run again (reproduce).

```python
import agentlab

lab = agentlab.Client()          # AGENTLAB_URL / AGENTLAB_TOKEN / AGENTLAB_CA_BUNDLE
print(lab.me())                  # who the token acts as, its role and scopes
for agent in lab.agents.list():
    print(agent["name"], agent["status"])
```

## Highlights

| | |
|---|---|
| **No dependencies** | The core uses the Python standard library only; pandas is optional (`open-agentlab[analysis]`) for DataFrames. |
| **Token scopes** | Every call needs an API token scope; what a token may do is its scopes intersected with its holder's role. |
| **Secure by default** | HTTPS to the platform's SDK gateway, certificates checked against the Registry CA, no token over plain HTTP to other machines. |
| **Plugins as classes** | Describe `<name>.conf.json` + `<name>.py` with a Python class and mount it with one `register()` call. |
| **Whole experiment workflow** | Datasets, Baselines, configuration check, saved runs, waiting, result rows, platform analyses. |
| **Reproducibility** | Export packages with a sha256 manifest and no secrets; import them in replay or reproduce mode. |
| **One error model** | Platform errors become exceptions carrying `status`, `code`, `message` and `details`. |

## Where to go next

- New to the SDK: [Installation](installation.md), then the [Quick start](quickstart.md).
- Connecting securely: [Configuration & connection](configuration.md), [Authentication & scopes](authentication.md),
  [Secure transport](security.md).
- Task-oriented guides: start with [Agents](guides/agents.md) or [Experiments & runs](guides/experiments.md).
- Every class and method: the [API reference](reference/index.md).
- Runnable scripts: [Examples](examples/index.md).

!!! note "Version"
    This documentation describes **open-agentlab 0.0.1**, which speaks SDK API **v1** of AgentLab platform
    **0.3.13** or newer. See [Version compatibility](compatibility.md).
