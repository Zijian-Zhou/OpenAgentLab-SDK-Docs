# Results & analysis

| Scope | Needed for |
|---|---|
| `results:read` | `lab.experiments.results`, `analysis`, `analyses`, `lab.runs.items` |
| `experiments:write` | `lab.experiments.analyze` |

`agentlab.analysis` works locally and needs no scope.

## The result table

`lab.experiments.results(key)` returns **one row per run**: the run's settings and its metrics flattened with dots
(`{"tokens": {"total": 9}}` becomes `"tokens.total": 9`).

| Columns | |
|---|---|
| Settings | `id`, `status`, `dataset`, `split`, `baseline`, `entry_agent`, `mode`, `strategy`, `trials`, `seed`, `limit`, `judger`, `started_at`, `ended_at` |
| Metrics | e.g. `accuracy`, `tokens.total`, … (whatever the platform computed for the run) |

```python
rows = lab.experiments.results("demo")
for row in rows:
    print(row["baseline"], row["dataset"], row.get("accuracy"))

df = lab.experiments.results("demo", as_dataframe=True)    # pandas: pip install "open-agentlab[analysis]"
```

Without pandas, `as_dataframe=True` raises `AgentLabError` ("pandas is not installed").

## Samples of a run

```python
items = lab.runs.items(run_id)                              # every sample: prediction, gold_answer, score, usage, collab ...
done = lab.runs.items(run_id, status="completed", trial=0)
df = lab.runs.items(run_id, as_dataframe=True)
```

A sample's `score` is the grade the platform stored: `"correct"` (`True` / `False` / `None`), `"score"`,
`"method"`, and `"methods"` with each bound scoring method's grade.

## Custom analysis: `agentlab.analysis`

Standard library only.

```python
from agentlab import analysis

rows = lab.experiments.results("demo")
analysis.pivot(rows, "accuracy", index="baseline", columns="dataset")   # {baseline: {dataset: mean accuracy}}
analysis.pivot(rows, "accuracy", aggregate=max)

items = lab.runs.items(run_id)
analysis.correct_of(items[0])                    # True / False / None
right, graded = analysis.correct_count(items)    # (right, graded)
analysis.accuracy(items)                         # right / graded, or None
analysis.wilson(right, graded)                   # 95 % Wilson interval (low, high)
analysis.accuracy(items, method="exact")         # by one bound scoring method

a, b = lab.runs.items(run_a), lab.runs.items(run_b)
analysis.paired(a, b)                            # {"both", "only_a", "only_b", "neither", "p_value"}
analysis.group_by(items, "trial")                # {trial: [items]}
analysis.group_by(items, analysis.correct_of)    # {True: [...], False: [...], None: [...]}
```

- `paired` compares two runs on the samples (same `index` and `trial`) graded in both: a McNemar test with an
  exact two-sided binomial p-value on the discordant pairs.
- `pivot` combines several rows in one cell with `aggregate` (default: the arithmetic mean, so the metric values
  should be numbers); rows without the metric are skipped.

## Analyses saved on the platform

The platform's **分析实验** (analyse experiment) action computes and stores an analysis of a completed experiment.

```python
saved = lab.experiments.analyze("demo")          # a new saved analysis (experiment completed)
latest = lab.experiments.analysis("demo")        # {"id", "runs", "data": {...}}
older = lab.experiments.analysis("demo", analysis_id=saved["id"])
every = lab.experiments.analyses("demo")         # all saved analyses
```

Example script: [`10_results_analysis.py`](../examples/10-results-analysis.md) (`--demo` runs offline without a token).
Reference: [agentlab.analysis](../reference/analysis.md), [Experiments & Runs](../reference/experiments.md).
