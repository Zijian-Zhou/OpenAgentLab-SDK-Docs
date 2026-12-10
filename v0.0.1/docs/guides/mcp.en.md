# MCP servers

`lab.mcp` manages the MCP server entries that Agents can use (an Agent lists them by name in its `mcp_servers`
option, see [Agents](agents.md)). It supports `list`, `get`, `create`, `update` and `delete`; records are
addressed by id or name. MCP servers are entries, not plugins.

| Scope | Needed for |
|---|---|
| `mcp:read` | `list`, `get` |
| `mcp:write` | `create`, `update`, `delete` (experiment manager role) |

Fields: `name`, `url`, `headers` (dict), `description`.

!!! note "Header values are write-only"
    `headers` may carry credentials. Responses only list the header **names**, never their values.

```python
server = lab.mcp.create(name="search", url="https://mcp.example.com/sse",
                        headers={"Authorization": "Bearer ..."}, description="web search")
print(server)                                   # headers: names only
lab.mcp.update(server["id"], description="web search tools")
lab.mcp.delete("search")
```

Example script: [`02_mcp_judgers.py`](../examples/02-mcp-judgers.md). Reference: [Resources](../reference/resources.md#mcp-servers-and-judgers).
