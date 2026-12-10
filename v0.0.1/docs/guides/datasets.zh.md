# 数据集

`lab.datasets` 管理数据集及其样本。数据集按**数字 id** 定位（实验引用数据集时可用名称，例如
`experiments.create(datasets=[...])`）。

| scope | 用途 |
|---|---|
| `datasets:read` | `list`、`get`、`items` |
| `datasets:write` | `create`、`upload`、`update`、`import_manifest`、`delete`（实验管理员角色） |

## 读取

```python
for ds in lab.datasets.list():
    print(ds["id"], ds["name"])
samples = lab.datasets.items(ds["id"], split="test")     # index、input、answer、choices、data 等
```

## 新建并上传样本

样本文件支持 JSONL、JSON、CSV、TSV、Parquet 与 ZIP，可传文件路径或 `(filename, bytes)`。
`input_field` 与 `answer_field` 指定问题列与参考答案列。

```python
ds = lab.datasets.create("mini", "mini.jsonl", input_field="question", answer_field="answer",
                         split="test", task_type="qa", description="three arithmetic questions")
lab.datasets.upload(ds["id"], ("more.jsonl", b'{"question": "9 - 4?", "answer": "5"}\n'),
                    mode="append", input_field="question", answer_field="answer")
lab.datasets.upload(ds["id"], "all.jsonl", mode="replace", input_field="question", answer_field="answer")
lab.datasets.update(ds["id"], description="arithmetic", version="1")
```

不带文件时，`create(name, **meta)` 只建立数据集记录。元数据字段：`task_type`、`answer_type`、`description`、
`version`、`source`、`license`。

## 清单导入

`import_manifest(key)` 按平台 `Datasets/` 目录中的清单（重新）导入数据集。导入在平台的后台任务中排队执行：
返回值是带 `"queued"`、`import_status` 为 `"running"` 的数据集记录，之后用 `get` 跟踪：

```python
lab.datasets.import_manifest(ds_id)
state = lab.datasets.get(ds_id)
print(state["import_status"], state.get("import_message"), state.get("items"))   # "done" / "failed"
```

## 删除

```python
lab.datasets.delete(ds["id"])
```

示例脚本：[`04_datasets.py`](../examples/04-datasets.md)。参考：[资源](../reference/resources.md#datasets)。
