# agentlab.analysis

Local analysis of result rows (`lab.experiments.results`) and run samples (`lab.runs.items`). Standard library only;
no platform call, no scope. See the [Results & analysis guide](../guides/results.md).

A sample's grade is its `score` dict as the platform stores it: `"correct"` (`True` / `False` / `None`), `"score"`,
`"method"`, and `"methods"` with each bound scoring method's grade.

| Function | Description | Returns |
|---|---|---|
| `correct_of(item, method=None)` | Whether the sample is right. With `method`: the grade of that scoring method (from `score["methods"][method]`, or `score` itself when `score["method"] == method`). | `True` / `False`, or `None` when there is no right / wrong grade |
| `correct_count(items, method=None)` | Right and graded samples. | `(right, graded)` |
| `accuracy(items, method=None)` | `right / graded`. | `float`, or `None` without graded samples |
| `wilson(right, total, z=1.96)` | Wilson score interval of `right / total` (95 % with the default `z`). | `(low, high)`, or `None` when `total` is 0 |
| `paired(items_a, items_b, method=None)` | McNemar comparison on the samples graded in both, matched by `(item["index"], item["trial"])`; exact two-sided binomial test on the discordant pairs. | `{"both", "only_a", "only_b", "neither", "p_value"}` |
| `pivot(rows, metric, index="baseline", columns="dataset", aggregate=None)` | `{index value: {column value: metric}}`; rows without the metric are skipped; several rows in a cell are combined with `aggregate` (a function of a list; default the arithmetic mean). | `dict` |
| `group_by(items, key)` | Groups by a field name or a function. | `{key: [items]}` |

```python
from agentlab import analysis

items = lab.runs.items(run_id)
right, graded = analysis.correct_count(items)
print(analysis.accuracy(items), analysis.wilson(right, graded))
print(analysis.paired(lab.runs.items(run_a), lab.runs.items(run_b)))
```
