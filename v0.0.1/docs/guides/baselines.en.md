# Baselines

A Baseline is a method an experiment compares: built into the platform, or added by mounting a controller, job or
memory plugin whose configuration has a `baseline` section. `lab.baselines` is **read-only**: `list()` and
`get(id)` (numeric id), scope `baselines:read`.

```python
for b in lab.baselines.list():
    print(b["id"], b["name"], b.get("kind"))
print(lab.baselines.get(3))
```

- **Add a Baseline**: mount a plugin with a `baseline` section, see [Plugins](plugins.md#plugins-that-become-baselines).
- **Configure a Baseline inside an experiment**: `lab.experiments.baseline_config` / `configure_baseline`, see
  [Experiments & runs](experiments.md#configure-baselines) (scope `experiments:write`).
- The `baselines:write` scope can be issued but no SDK API endpoint uses it yet.

Example script: [`05_baselines.py`](../examples/05-baselines.md). Reference: [Resources](../reference/resources.md#baselines).
