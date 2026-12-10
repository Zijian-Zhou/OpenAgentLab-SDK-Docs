# Baseline

Baseline 是实验中进行比较的方法：由平台内置，或通过挂载配置中带 `baseline` 段的控制器、作业或记忆插件新增。
`lab.baselines` 是**只读**资源：`list()` 与 `get(id)`（数字 id），scope 为 `baselines:read`。

```python
for b in lab.baselines.list():
    print(b["id"], b["name"], b.get("kind"))
print(lab.baselines.get(3))
```

- **新增 Baseline**：挂载带 `baseline` 段的插件，参见[插件](plugins.md#plugins-that-become-baselines)。
- **在实验内配置 Baseline**：`lab.experiments.baseline_config` / `configure_baseline`，参见
  [实验与运行](experiments.md#configure-baselines)（scope `experiments:write`）。
- `baselines:write` 可以签发，但目前没有 SDK API 端点使用它。

示例脚本：[`05_baselines.py`](../examples/05-baselines.md)。参考：[资源](../reference/resources.md#baselines)。
