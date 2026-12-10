# MCP 服务器

`lab.mcp` 管理 Agent 可使用的 MCP 服务器条目（Agent 在 `mcp_servers` 选项中按名称引用，参见 [Agent](agents.md)）。
支持 `list`、`get`、`create`、`update` 与 `delete`，按 id 或名称定位记录。MCP 服务器是条目，不是插件。

| scope | 用途 |
|---|---|
| `mcp:read` | `list`、`get` |
| `mcp:write` | `create`、`update`、`delete`（实验管理员角色） |

字段：`name`、`url`、`headers`（字典）、`description`。

!!! note "请求头的值只写不读"
    `headers` 中可能含有凭据。响应中只列出请求头的**名称**，从不返回其值。

```python
server = lab.mcp.create(name="search", url="https://mcp.example.com/sse",
                        headers={"Authorization": "Bearer ..."}, description="web search")
print(server)                                   # headers 只含名称
lab.mcp.update(server["id"], description="web search tools")
lab.mcp.delete("search")
```

## 从文件读取

字段可以来自 JSON 文件，Key 取自环境变量（`"${NAME}"`）。模板：[`mcp-server.json`](../config-files/templates.md#mcp-server)。规则见[配置文件](../config-files/index.md)。

```python
lab.mcp.create(from_file="mcp-server.json")
```

示例脚本：[`02_mcp_judgers.py`](../examples/02-mcp-judgers.md)。参考：[资源](../reference/resources.md#mcp-servers-and-judgers)。
