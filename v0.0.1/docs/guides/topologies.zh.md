# 拓扑

`lab.topologies` 管理 MAS 拓扑：一组成员 Agent、可选的协调者以及它们之间的连接。拓扑按**数字 id** 定位，
其中的 Agent 按名称（或 id）引用。

| scope | 用途 |
|---|---|
| `topologies:read` | `list`、`get` |
| `topologies:write` | `create`、`update`、`link`、`set_link`、`unlink`、`delete`（实验管理员角色） |

## 拓扑类型

`topology` 参数取平台支持的类型之一：`star`、`tree`、`chain`、`layered`、`dag`、`decentralized`（默认）、
`fully_connected`、`ring`、`blackboard`、`custom_graph`、`dynamic`、`hybrid`。`star`、`tree` 等类型需要协调者
（中心节点或根节点）。允许建立哪些连接由拓扑类型决定。

## 新建、连接、修改、删除

```python
team = lab.topologies.create("team", "star", coordinator="Hub", agents=["Hub", "W1", "W2"],
                             description="one hub, two workers")
made = lab.topologies.link(team["id"], "Hub", ["W1", "W2"], bidirectional=True)
print(made)                                       # {"created": [...], "skipped": [...], "rejected": [...]}

link_id = made["created"][0]["id"]
lab.topologies.set_link(team["id"], link_id, enabled=False)   # 停用一条连接
lab.topologies.unlink(team["id"], link_id)                    # 删除这条连接

lab.topologies.update(team["id"], agents=["Hub", "W1"])       # 成员替换为给定列表
lab.topologies.delete(team["id"])                             # 移入回收站（可在页面恢复）
```

- `link(key, sources, targets, *, relation="peer", bidirectional=False, enabled=True)` 在每个源与每个目标之间建立
  拓扑类型所允许的连接；`sources` 与 `targets` 可以是一个名称或名称列表。
- `update(key, **fields)` 接受 `name`、`description`、`topology`、`status`、`coordinator`、`agents`。设置 `agents`
  后，不在列表中的 Agent 的连接会被删除；协调者不在列表中时也会被清除。

拓扑用于协同任务（`tasks.submit(..., mas=...)`）与 Baseline 配置（`mas`）。

## 从文件读取

字段可以来自 JSON 文件，Key 取自环境变量（`"${NAME}"`）。模板：[`topology.json`](../config-files/templates.md#topology)。规则见[配置文件](../config-files/index.md)。

```python
lab.topologies.create(from_file="topology.json")
```

示例脚本：[`06_topologies.py`](../examples/06-topologies.md)。参考：[资源](../reference/resources.md#topologies)。
