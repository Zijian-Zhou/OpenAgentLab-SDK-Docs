# 更新日志

## 0.0.1 — 首个版本

`open-agentlab` 的第一个版本，对应 AgentLab 平台 0.3.13（SDK API v1）。

- `agentlab.Client`：API Token 认证；默认 HTTPS，可指定 CA 文件（`verify=`、`AGENTLAB_CA_BUNDLE`）；拒绝经明文 HTTP
  向其他主机发送 Token（`allow_insecure=`）；SDK API 版本检查；底层 `request` / `get` / `post` / `patch` / `delete` /
  `paginate`。
- 资源：LLM 与 Embedding 条目、MCP 服务器、LLM Judger（完整的增删改查）；Agent（按向导规则检查后新建、dry run、配置、
  生命周期、重建、恢复暂停、移除容器、删除）与 Host Node 命令；数据集（样本文件、追加 / 替换、清单导入）；
  Baseline（只读）；拓扑（成员、连接）；任务（单 Agent 或协同提交、等待、回放、导出、导入）。
- `agentlab.replay`：`Replay` 及离线 HTML 视图（`show()`、`to_html()`、`save()`），支持英文或中文（`lang=`），页面内可切换 EN / 中文。
- `agentlab.plugins`：`BaseAgent`、`LLM`、`Embedding`、`Memory`、`AgentConfig`、`Controller`、`Job`，提供
  `files()`、`register()`、`unregister()`；`lab.plugins.list / mount / unmount`。
- 实验与运行：数据集、Baseline、评分绑定、Baseline 配置、配置检查、保存运行、运行控制、归档、复用、配置导出 / 导入、
  以结果行或 DataFrame 获取结果、保存的分析、实验包（导出；以回放或复现模式导入）。
- 配置文件（`agentlab.configfile`）：从 JSON 文件读取配置——新建 / 修改以及 `tasks.submit`、`experiments.create_runs`
  支持 `from_file=`，dict 类选项（Agent 的 `config`、`params`、`values` 等）可写成 JSON 路径；支持 `"//"` 注释与用环境变量
  填入 `${NAME}`；`agents.config(..., path=)` 与 `experiments.export_config(..., path=)` 可保存到文件。模板见文档的「配置模板」页面。
- `agentlab.analysis`：`correct_of`、`correct_count`、`accuracy`、`wilson`、`paired`、`pivot`、`group_by`。
- 异常：`AgentLabError`、`ValidationError`、`AuthenticationError`、`PermissionDenied`、`NotFound`、`Conflict`、
  `IncompatiblePlatform`。
