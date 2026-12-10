# Topologies

`lab.topologies` manages MAS topologies: a set of member Agents, an optional coordinator and the links between
them. A topology is addressed by its **numeric id**; Agents inside it by name (or id).

| Scope | Needed for |
|---|---|
| `topologies:read` | `list`, `get` |
| `topologies:write` | `create`, `update`, `link`, `set_link`, `unlink`, `delete` (experiment manager role) |

## Topology types

The `topology` argument is one of the platform's types: `star`, `tree`, `chain`, `layered`, `dag`,
`decentralized` (default), `fully_connected`, `ring`, `blackboard`, `custom_graph`, `dynamic`, `hybrid`. Types such as
`star` and `tree` need a coordinator (the hub or root). The type decides which links are allowed.

## Create, link, change, delete

```python
team = lab.topologies.create("team", "star", coordinator="Hub", agents=["Hub", "W1", "W2"],
                             description="one hub, two workers")
made = lab.topologies.link(team["id"], "Hub", ["W1", "W2"], bidirectional=True)
print(made)                                       # {"created": [...], "skipped": [...], "rejected": [...]}

link_id = made["created"][0]["id"]
lab.topologies.set_link(team["id"], link_id, enabled=False)   # disable one link
lab.topologies.unlink(team["id"], link_id)                    # remove it

lab.topologies.update(team["id"], agents=["Hub", "W1"])       # members become exactly these
lab.topologies.delete(team["id"])                             # into the recycle bin (restorable on the page)
```

- `link(key, sources, targets, *, relation="peer", bidirectional=False, enabled=True)` creates a link from every
  source to every target that the type allows; `sources` and `targets` are a name or a list of names.
- `update(key, **fields)` accepts `name`, `description`, `topology`, `status`, `coordinator`, `agents`. Setting
  `agents` removes the links of Agents left out, and the coordinator if it is left out.

Topologies are used by collaborative tasks (`tasks.submit(..., mas=...)`) and by Baseline configuration (`mas`).

## From a file

The fields can come from a JSON file; keys come from environment variables (`"${NAME}"`). Templates: [`topology.json`](../config-files/templates.md#topology). Rules: [Configuration files](../config-files/index.md).

```python
lab.topologies.create(from_file="topology.json")
```

Example script: [`06_topologies.py`](../examples/06-topologies.md). Reference: [Resources](../reference/resources.md#topologies).
