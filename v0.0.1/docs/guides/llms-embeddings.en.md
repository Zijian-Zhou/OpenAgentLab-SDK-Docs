# LLM & Embedding entries

`lab.llms` and `lab.embeddings` manage the platform's LLM and Embedding entries: the model endpoints that Agents,
Judgers and jobs use. Both support `list`, `get`, `create`, `update` and `delete`, and address a record by id or
name.

| Scope | Needed for |
|---|---|
| `llms:read` | `list`, `get` (both LLMs and Embeddings) |
| `llms:write` | `create`, `update`, `delete`; the token's user must also be a system administrator |

## Fields

| Entry | Fields |
|---|---|
| LLM | `provider`, `model_name`, `package`, `url`, `api_key` (write-only), `clear_api_key`, `thinking` (`True` / `False` / `None`), `temperature`, `max_tokens`, `cached_price`, `missed_price`, `output_price`, `currency`, `name`, `description` |
| Embedding | `name`, `provider`, `model_name`, `package`, `url`, `dims`, `params` (dict), `api_key` (write-only), `clear_api_key`, `description` |

!!! note "Keys are write-only"
    `api_key` is stored encrypted and never returned by any call. `clear_api_key=True` removes it.

## Usage

```python
llm = lab.llms.create(provider="deepseek", model_name="deepseek-chat",
                      url="https://api.deepseek.com/v1", api_key="sk-...")
lab.llms.update(llm["id"], temperature=0.2)      # PATCH: only the fields given change
lab.llms.update(llm["id"], clear_api_key=True)   # remove the stored key
print(lab.llms.get(llm["name"]))                 # by id or by name
lab.llms.delete(llm["id"])

emb = lab.embeddings.create(name="my-embedding", provider="openai", model_name="text-embedding-3-small",
                            url="https://api.openai.com/v1", dims=1536, api_key="sk-...", params={})
```

The platform validates the fields as its own entry form does; invalid input raises `ValidationError` with the
field messages in `details`. Implementations of new providers are mounted as plugins, see
[Plugins](plugins.md) (`plugins.LLM`, `plugins.Embedding`).

## From a file

The fields can come from a JSON file; keys come from environment variables (`"${NAME}"`). Templates: [`llm.json`](../config-files/templates.md#llm), [`embedding.json`](../config-files/templates.md#embedding). Rules: [Configuration files](../config-files/index.md).

```python
lab.llms.create(from_file="llm.json", temperature=0.1)   # the keywords win over the file
lab.embeddings.create(from_file="embedding.json")
```

Example script: [`01_llms_embeddings.py`](../examples/01-llms-embeddings.md). Reference: [Resources](../reference/resources.md#llms-and-embeddings).
