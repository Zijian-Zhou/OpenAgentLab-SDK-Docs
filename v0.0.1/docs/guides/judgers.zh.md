# LLM Judger

LLM Judger 使用一个 LLM 条目和一个提示模板为答案评分，实验运行可以使用它（运行的 `judger` 设置，参见[实验与运行](experiments.md)）。
`lab.judgers` 支持 `list`、`get`、`create`、`update` 与 `delete`，按 id 或名称定位记录。

| scope | 用途 |
|---|---|
| `judgers:read` | `list`、`get` |
| `judgers:write` | `create`、`update`、`delete`（实验管理员角色） |

| 字段 | 说明 |
|---|---|
| `name` | Judger 名称 |
| `llm` | 所用的 LLM 条目（id 或名称） |
| `prompt_template` | 评分提示；可用占位符 `{task}`、`{reference}`、`{answer}`、`{rubric}` |
| `description` | 说明 |

```python
template = ("Task: {task}\nReference: {reference}\nAnswer: {answer}\nRubric: {rubric}\n"
            "Reply CORRECT or INCORRECT.")
judge = lab.judgers.create(name="judge-1", llm="my-llm", prompt_template=template)
lab.judgers.update(judge["id"], description="strict grading")
lab.judgers.delete(judge["id"])
```

## 从文件读取

字段可以来自 JSON 文件，Key 取自环境变量（`"${NAME}"`）。模板：[`judger.json`](../config-files/templates.md#judger)。规则见[配置文件](../config-files/index.md)。

```python
lab.judgers.create(from_file="judger.json")
```

示例脚本：[`02_mcp_judgers.py`](../examples/02-mcp-judgers.md)。参考：[资源](../reference/resources.md#mcp-servers-and-judgers)。
