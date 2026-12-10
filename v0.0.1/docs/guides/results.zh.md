# 结果与分析

| scope | 用途 |
|---|---|
| `results:read` | `lab.experiments.results`、`analysis`、`analyses`、`lab.runs.items` |
| `experiments:write` | `lab.experiments.analyze` |

`agentlab.analysis` 在本地运行，不需要 scope。

## 结果表

`lab.experiments.results(key)` 返回**每个运行一行**：包含运行的设置，以及用点号扁平化的指标
（`{"tokens": {"total": 9}}` 变为 `"tokens.total": 9`）。

| 列 | |
|---|---|
| 设置 | `id`、`status`、`dataset`、`split`、`baseline`、`entry_agent`、`mode`、`strategy`、`trials`、`seed`、`limit`、`judger`、`started_at`、`ended_at` |
| 指标 | 如 `accuracy`、`tokens.total` 等（平台为该运行计算的指标） |

```python
rows = lab.experiments.results("demo")
for row in rows:
    print(row["baseline"], row["dataset"], row.get("accuracy"))

df = lab.experiments.results("demo", as_dataframe=True)    # pandas：pip install "open-agentlab[analysis]"
```

未安装 pandas 时，`as_dataframe=True` 抛出 `AgentLabError`（“pandas is not installed”）。

## 运行的样本

```python
items = lab.runs.items(run_id)                              # 全部样本：prediction、gold_answer、score、usage、collab 等
done = lab.runs.items(run_id, status="completed", trial=0)
df = lab.runs.items(run_id, as_dataframe=True)
```

样本的 `score` 是平台保存的评分：`"correct"`（`True` / `False` / `None`）、`"score"`、`"method"`，以及记录每个
已绑定评分方法结果的 `"methods"`。

## 自定义分析：`agentlab.analysis`

只依赖标准库。

```python
from agentlab import analysis

rows = lab.experiments.results("demo")
analysis.pivot(rows, "accuracy", index="baseline", columns="dataset")   # {baseline: {dataset: 平均准确率}}
analysis.pivot(rows, "accuracy", aggregate=max)

items = lab.runs.items(run_id)
analysis.correct_of(items[0])                    # True / False / None
right, graded = analysis.correct_count(items)    # (正确数, 已评分数)
analysis.accuracy(items)                         # 正确数 / 已评分数，或 None
analysis.wilson(right, graded)                   # 95% Wilson 置信区间 (low, high)
analysis.accuracy(items, method="exact")         # 按某个已绑定的评分方法

a, b = lab.runs.items(run_a), lab.runs.items(run_b)
analysis.paired(a, b)                            # {"both", "only_a", "only_b", "neither", "p_value"}
analysis.group_by(items, "trial")                # {trial: [样本]}
analysis.group_by(items, analysis.correct_of)    # {True: [...], False: [...], None: [...]}
```

- `paired` 在两个运行都已评分的共同样本（`index` 与 `trial` 相同）上进行比较：McNemar 检验，对不一致样本对计算
  精确双侧二项检验的 p 值。
- `pivot` 用 `aggregate` 合并落在同一单元格的多行（默认取算术平均，因此指标值应为数字）；没有该指标的行被跳过。

## 平台保存的分析

平台的「分析实验」操作会对已完成的实验进行分析并保存结果。

```python
saved = lab.experiments.analyze("demo")          # 新建一次保存的分析（实验须已完成）
latest = lab.experiments.analysis("demo")        # {"id", "runs", "data": {...}}
older = lab.experiments.analysis("demo", analysis_id=saved["id"])
every = lab.experiments.analyses("demo")         # 全部已保存的分析
```

示例脚本：[`10_results_analysis.py`](../examples/10-results-analysis.md)（`--demo` 无需 Token 即可离线运行）。
参考：[agentlab.analysis](../reference/analysis.md)、[实验与运行](../reference/experiments.md)。
