# LLM 与 Embedding 条目

`lab.llms` 与 `lab.embeddings` 管理平台的 LLM 与 Embedding 条目，即 Agent、Judger 与作业所使用的模型端点。两者都支持
`list`、`get`、`create`、`update` 与 `delete`，按 id 或名称定位记录。

| scope | 用途 |
|---|---|
| `llms:read` | `list`、`get`（LLM 与 Embedding 共用） |
| `llms:write` | `create`、`update`、`delete`；Token 持有人还必须是系统管理员 |

## 字段

| 条目 | 字段 |
|---|---|
| LLM | `provider`、`model_name`、`package`、`url`、`api_key`（只写）、`clear_api_key`、`thinking`（`True` / `False` / `None`）、`temperature`、`max_tokens`、`cached_price`、`missed_price`、`output_price`、`currency`、`name`、`description` |
| Embedding | `name`、`provider`、`model_name`、`package`、`url`、`dims`、`params`（字典）、`api_key`（只写）、`clear_api_key`、`description` |

!!! note "Key 只写不读"
    `api_key` 加密存储，任何调用都不会返回。`clear_api_key=True` 可清除已保存的 Key。

## 用法

```python
llm = lab.llms.create(provider="deepseek", model_name="deepseek-chat",
                      url="https://api.deepseek.com/v1", api_key="sk-...")
lab.llms.update(llm["id"], temperature=0.2)      # PATCH：只修改传入的字段
lab.llms.update(llm["id"], clear_api_key=True)   # 清除已保存的 Key
print(lab.llms.get(llm["name"]))                 # 按 id 或名称获取
lab.llms.delete(llm["id"])

emb = lab.embeddings.create(name="my-embedding", provider="openai", model_name="text-embedding-3-small",
                            url="https://api.openai.com/v1", dims=1536, api_key="sk-...", params={})
```

平台按其条目表单的规则校验字段；输入不合法时抛出 `ValidationError`，`details` 中给出各字段的错误信息。
新的模型提供方实现以插件形式挂载，参见[插件](plugins.md)（`plugins.LLM`、`plugins.Embedding`）。

## 从文件读取

字段可以来自 JSON 文件，Key 取自环境变量（`"${NAME}"`）。模板：[`llm.json`](../config-files/templates.md#llm)、[`embedding.json`](../config-files/templates.md#embedding)。规则见[配置文件](../config-files/index.md)。

```python
lab.llms.create(from_file="llm.json", temperature=0.1)   # 关键字参数优先于文件
lab.embeddings.create(from_file="embedding.json")
```

示例脚本：[`01_llms_embeddings.py`](../examples/01-llms-embeddings.md)。参考：[资源](../reference/resources.md#llms-and-embeddings)。
