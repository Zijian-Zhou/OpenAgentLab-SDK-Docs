# Agents

`lab.agents` creates and runs Agents: containers on a Host Node, each with an LLM, a BaseAgent and a configuration.
An Agent is addressed by its **name**.

| Scope | Needed for |
|---|---|
| `agents:read` | `list`, `get`, `config`, `lab.commands.get` / `wait` |
| `agents:write` | `check`, `create`, `configure`, `start`, `stop`, `restart`, `rebuild`, `unpause`, `remove_container`, `delete` (experiment manager role) |

## List and inspect

```python
for agent in lab.agents.list():                  # active Agents
    print(agent["name"], agent["status"])
retired = lab.agents.list(retired=True)          # retired Agents included
print(lab.agents.get("Solver"))
cfg = lab.agents.config("Solver")                # active configuration (secrets masked) and its version
```

## Create

`create` runs the same checks as the platform's **新建 Agent** (new Agent) wizard. `check` performs them without
creating anything (a dry run) and returns the checked configuration, secrets masked.

```python
lab.agents.check("Solver", host="host-1", llm="my-llm", base_agent="agentlab")     # dry run
made = lab.agents.create("Solver", host="host-1", llm="my-llm", base_agent="agentlab",
                         config={"agent": {"description": "A math solver"}})
lab.commands.wait(made["command"])               # the container is built on the Host Node
```

`host`, `llm` and `base_agent` are given by name (or id for the Host Node and LLM). Optional keyword options:

| Option | Meaning |
|---|---|
| `port` | Agent port |
| `image` | Container image |
| `llm_api_key` | A key for the LLM, instead of the entry's |
| `base_agent_params` | dict of BaseAgent parameters |
| `template` | An Agent configuration template (an `agent` plugin) |
| `config` | dict merged into the configuration |
| `memory` | `{"plugin", "params", "embedding"}` |
| `mcp_servers` | list of MCP server names |
| `web_enabled`, `web_password` | The Agent's web page and its password |

`create` returns `{"agent", "command"}`; with `dry_run=True` (what `check` does) only the checked, masked configuration.

## Commands: asynchronous Host Node work

Work on a Host Node is asynchronous. `create`, `start`, `stop`, `restart`, `rebuild`, `unpause` and
`remove_container` return a **command** (`{"kind", "id", "status", "done", ...}`). Follow it with `lab.commands`:

```python
command = lab.agents.restart("Solver")
print(lab.commands.get(command))                 # current state, once
state = lab.commands.wait(command, timeout=600, interval=3)   # until done; AgentLabError on timeout
print(state["status"])
```

## Configure

`configure` saves a new configuration version and rebuilds the container. Masked secrets that you send back
unchanged keep their stored values.

```python
cfg = lab.agents.config("Solver")["config"]
cfg["agent"]["description"] = "A careful math solver"
lab.agents.configure("Solver", cfg, notes="update description")
```

## Lifecycle

```python
lab.commands.wait(lab.agents.stop("Solver"))
lab.commands.wait(lab.agents.start("Solver"))
lab.commands.wait(lab.agents.rebuild("Solver", image=None))   # image="..." switches the image
lab.commands.wait(lab.agents.remove_container("Solver"))      # container only; record and data stay
lab.agents.delete("Solver")                                   # record, container and data
```

- `delete` is refused while tasks are linked to the Agent.
- `unpause` resumes an Agent that a reproduce import created paused, see [Export & import](export-import.md).

## From a file

The fields can come from a JSON file; keys come from environment variables (`"${NAME}"`). Templates: [`agent.json`](../config-files/templates.md#agent), [`agent-config.json`](../config-files/templates.md#agent-config). Rules: [Configuration files](../config-files/index.md).

```python
lab.agents.check(from_file="agent.json")                       # config: "agent-config.json" beside it
lab.agents.config("Solver", path="solver.json")                # save, edit, then:
lab.agents.configure("Solver", "solver.json")
```

Example script: [`03_agents.py`](../examples/03-agents.md). Reference: [Resources](../reference/resources.md#agents).
