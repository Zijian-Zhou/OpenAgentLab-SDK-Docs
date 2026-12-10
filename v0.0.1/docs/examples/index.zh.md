# 示例

可运行的示例脚本，每个脚本演示一类功能。每个脚本都有单独的页面，介绍它演示的内容、运行方法并给出完整源代码；
可在各页面下载单个脚本，或[下载全部脚本的 zip](files/open-agentlab-examples-v0.0.1.zip)（解压后在 `examples/` 中运行）。

## 约定

- **不加 `--apply` 时只做只读操作。** 加上 `--apply` 才会新建、修改、删除；所建的临时资源以 `sdk-example-…`
  命名（插件为 `sdk_example_…`），并在 `finally` 中清理。`09_experiments.py --keep` 会保留实验供 10、11 使用。
- 连接信息来自 `AGENTLAB_URL`、`AGENTLAB_TOKEN` 与 `AGENTLAB_CA_BUNDLE`。仅示例使用的变量：`AGENTLAB_ALLOW_INSECURE=1`
  （允许经明文 HTTP 访问其他主机，不推荐）与 `AGENTLAB_EXAMPLE_LLM_KEY`（`01` 新建临时 LLM 条目所用的 Key，默认占位 `sk-...`）。
- 脚本从不打印或写入 Token、Key。
- 会消耗 LLM 调用或占用 Host Node 资源的步骤（`03`、`07`、`09`、`11` 的复现导入）建议在测试平台上运行。
- 每个脚本都支持 `--help`。使用下载的文件运行时，请先安装 SDK（[安装](../installation.md)）；在 SDK 仓库内运行且未安装 SDK 时，脚本会自动把 `../src` 加入 `sys.path`。

## 脚本一览

| 脚本 | 内容 | scope | 是否改变状态 |
|---|---|---|---|
| [`00_connect.py`](00-connect.md) | `Client()`（环境变量、`verify=`、默认 HTTPS、拒绝明文 HTTP）、`info`、`me`、底层 `get` / `paginate`、异常类型 | 任意有效 Token；`agents:read` | 否 |
| [`01_llms_embeddings.py`](01-llms-embeddings.md) | `llms` / `embeddings`：`list`、`get`、`create`（Key 只写）、`update`（PATCH、`clear_api_key`）、`delete` | `llms:read`；`llms:write` | `--apply` |
| [`02_mcp_judgers.py`](02-mcp-judgers.md) | `mcp`、`judgers`：`list`、`get`、`create`、`update`、`delete` | `mcp:*`、`judgers:*`、`llms:read` | `--apply` |
| [`03_agents.py`](03-agents.md) | `agents`：`list(retired=)`、`get`、`config`、`check`、`create`、`configure`、`start` / `stop` / `restart`、`rebuild`、`remove_container`、`delete`；`commands.get` / `wait` | `agents:read`；`agents:write` | `--apply`（在 Host Node 上建容器） |
| [`04_datasets.py`](04-datasets.md) | `datasets`：`list`、`get`、`items(split=)`、带文件 `create`、`upload`（追加 / 替换）、`update`、`import_manifest`、`delete` | `datasets:read`；`datasets:write` | `--apply` |
| [`05_baselines.py`](05-baselines.md) | `baselines.list` / `get`；`plugins.list` 中的控制器与作业插件 | `baselines:read`、`plugins:read` | 否 |
| [`06_topologies.py`](06-topologies.md) | `topologies`：`list`、`get`、`create`、`link`、`set_link`、`unlink`、`update`（成员）、`delete` | `topologies:read`；`topologies:write` | `--apply` |
| [`07_tasks.py`](07-tasks.md) | `tasks`：`list(roots=, agent=, status=)`、`get`、`replay`（`--show` 打开 HTML 视图）、`submit`（单 Agent / `mas=`）、`wait` | `tasks:read`；`tasks:write` | `--apply`（消耗 LLM 调用） |
| [`08_plugins_register.py`](08-plugins-register.md) | `agentlab.plugins` 各类、`files()`、`register(replace=)`、`unregister`；`plugins.list`。插件代码：[`plugins/sdk_example_vote.py`](08-plugins-register.md) | `plugins:read`；`plugins:mount` | `--apply` |
| [`09_experiments.py`](09-experiments.md) | `experiments`：新建、修改、数据集 / Baseline、`bind_scoring`、`baseline_config`、`configure_baseline`、`check`（`force` / `unify`）、`runs`、`create_runs`、`start_runs`、`archive` / `unarchive`、`reuse`、`export_config` / `import_config`、`delete`；`runs`：`get`、`delete`、`pause`、`resume`、`cancel`、`retry_failed`、`rescore`、`wait` | `experiments:read`、`baselines:read`、`datasets:read`；`experiments:write` | `--apply`（消耗 LLM 调用） |
| [`10_results_analysis.py`](10-results-analysis.md) | `experiments.results(as_dataframe=)`、`runs.items(...)`、`analyze` / `analysis` / `analyses`；`agentlab.analysis` 全部函数。`--demo` 离线运行 | `experiments:read`、`results:read`；`experiments:write` | `--apply`（新建一次保存的分析） |
| [`11_export_import.py`](11-export-import.md) | `experiments.export(replays=)`、`tasks.export`、`experiments.import_package`（`replay` / `reproduce`、`mount=`、`host=`）、`tasks.import_package`、`agents.unpause` | `experiments:export`；`experiments:write`、`tasks:write`、`agents:write` | 导出只写本地文件；导入需 `--apply` |

[`_common.py`](common.md) 是共用的小工具（连接、`--apply` 开关、打印）。

## 运行

```bash
cd examples
python 00_connect.py
python 10_results_analysis.py --demo                   # 离线，不需要 Token
python 01_llms_embeddings.py                           # 只读
python 01_llms_embeddings.py --apply                   # 新建 sdk-example-llm 等，最后删除
python 03_agents.py --host <Host Node> --llm <LLM 条目> --apply
python 06_topologies.py --coordinator Hub --members W1 W2 --apply
python 07_tasks.py --show                              # 最近一个根任务的回放页面（--task-id 指定任务）
python 07_tasks.py --agent <Agent> --apply
python 09_experiments.py --dataset <数据集> --baseline <Baseline> --entry-agent <Agent> --apply --keep
python 10_results_analysis.py sdk-example-exp
python 11_export_import.py --experiment sdk-example-exp --out ./exports --apply
```

脚本 11 的复现导入会在 Host Node 上新建 Agent 与拓扑，导入的任务树也会留在平台上：SDK 没有一并删除它们的接口，
请按输出的 notes 在平台页面清理。
