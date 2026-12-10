# Datasets

`lab.datasets` manages datasets and their samples. A dataset is addressed by its **numeric id** (names are accepted
where an experiment refers to datasets, e.g. `experiments.create(datasets=[...])`).

| Scope | Needed for |
|---|---|
| `datasets:read` | `list`, `get`, `items` |
| `datasets:write` | `create`, `upload`, `update`, `import_manifest`, `delete` (experiment manager role) |

## Read

```python
for ds in lab.datasets.list():
    print(ds["id"], ds["name"])
samples = lab.datasets.items(ds["id"], split="test")     # index, input, answer, choices, data ...
```

## Create and upload samples

Sample files may be JSONL, JSON, CSV, TSV, Parquet or ZIP, given as a path or as `(filename, bytes)`.
`input_field` and `answer_field` name the columns that hold the question and the reference answer.

```python
ds = lab.datasets.create("mini", "mini.jsonl", input_field="question", answer_field="answer",
                         split="test", task_type="qa", description="three arithmetic questions")
lab.datasets.upload(ds["id"], ("more.jsonl", b'{"question": "9 - 4?", "answer": "5"}\n'),
                    mode="append", input_field="question", answer_field="answer")
lab.datasets.upload(ds["id"], "all.jsonl", mode="replace", input_field="question", answer_field="answer")
lab.datasets.update(ds["id"], description="arithmetic", version="1")
```

Without a file, `create(name, **meta)` makes the dataset's record only. Metadata fields: `task_type`,
`answer_type`, `description`, `version`, `source`, `license`.

## Manifest import

`import_manifest(key)` (re)imports a dataset from its manifest in the platform's `Datasets/` folder. The import is
queued on the platform's worker: the answer is the dataset with `"queued"` and `import_status` `"running"`. Follow
it with `get`:

```python
lab.datasets.import_manifest(ds_id)
state = lab.datasets.get(ds_id)
print(state["import_status"], state.get("import_message"), state.get("items"))   # "done" / "failed"
```

## Delete

```python
lab.datasets.delete(ds["id"])
```

Example script: [`04_datasets.py`](../examples/04-datasets.md). Reference: [Resources](../reference/resources.md#datasets).
