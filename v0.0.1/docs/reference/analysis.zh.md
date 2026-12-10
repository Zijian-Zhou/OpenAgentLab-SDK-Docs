# agentlab.analysis

在本地分析结果行（`lab.experiments.results`）与运行样本（`lab.runs.items`）。只依赖标准库；不调用平台，不需要 scope。
参见[结果与分析指南](../guides/results.md)。

样本的评分即平台保存的 `score` 字典：`"correct"`（`True` / `False` / `None`）、`"score"`、`"method"`，以及记录每个
已绑定评分方法结果的 `"methods"`。

| 函数 | 说明 | 返回值 |
|---|---|---|
| `correct_of(item, method=None)` | 样本是否正确。给出 `method` 时取该评分方法的结果（来自 `score["methods"][method]`，或在 `score["method"] == method` 时取 `score` 本身）。 | `True` / `False`；没有对错评分时为 `None` |
| `correct_count(items, method=None)` | 正确数与已评分数。 | `(right, graded)` |
| `accuracy(items, method=None)` | `right / graded`。 | `float`；没有已评分样本时为 `None` |
| `wilson(right, total, z=1.96)` | `right / total` 的 Wilson 置信区间（默认 `z` 对应 95%）。 | `(low, high)`；`total` 为 0 时为 `None` |
| `paired(items_a, items_b, method=None)` | 在两者都已评分的样本上做 McNemar 比较，按 `(item["index"], item["trial"])` 配对；对不一致样本对做精确双侧二项检验。 | `{"both", "only_a", "only_b", "neither", "p_value"}` |
| `pivot(rows, metric, index="baseline", columns="dataset", aggregate=None)` | `{行值: {列值: 指标}}`；没有该指标的行被跳过；同一单元格的多行用 `aggregate`（接收列表的函数，默认取算术平均）合并。 | `dict` |
| `group_by(items, key)` | 按字段名或函数分组。 | `{key: [样本]}` |

```python
from agentlab import analysis

items = lab.runs.items(run_id)
right, graded = analysis.correct_count(items)
print(analysis.accuracy(items), analysis.wilson(right, graded))
print(analysis.paired(lab.runs.items(run_a), lab.runs.items(run_b)))
```
