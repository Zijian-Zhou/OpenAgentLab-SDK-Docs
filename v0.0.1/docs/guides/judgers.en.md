# LLM Judgers

An LLM Judger grades answers with an LLM entry and a prompt template. Experiment runs can use one (the `judger`
setting of a run, see [Experiments & runs](experiments.md)). `lab.judgers` supports `list`, `get`, `create`,
`update` and `delete`; records are addressed by id or name.

| Scope | Needed for |
|---|---|
| `judgers:read` | `list`, `get` |
| `judgers:write` | `create`, `update`, `delete` (experiment manager role) |

| Field | Meaning |
|---|---|
| `name` | Judger name |
| `llm` | The LLM entry, by id or name |
| `prompt_template` | The grading prompt; placeholders `{task}`, `{reference}`, `{answer}`, `{rubric}` |
| `description` | Free text |

```python
template = ("Task: {task}\nReference: {reference}\nAnswer: {answer}\nRubric: {rubric}\n"
            "Reply CORRECT or INCORRECT.")
judge = lab.judgers.create(name="judge-1", llm="my-llm", prompt_template=template)
lab.judgers.update(judge["id"], description="strict grading")
lab.judgers.delete(judge["id"])
```

## From a file

The fields can come from a JSON file; keys come from environment variables (`"${NAME}"`). Templates: [`judger.json`](../config-files/templates.md#judger). Rules: [Configuration files](../config-files/index.md).

```python
lab.judgers.create(from_file="judger.json")
```

Example script: [`02_mcp_judgers.py`](../examples/02-mcp-judgers.md). Reference: [Resources](../reference/resources.md#mcp-servers-and-judgers).
