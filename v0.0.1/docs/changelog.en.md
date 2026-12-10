# Changelog

## 0.0.1 — initial release

First version of `open-agentlab`, for AgentLab platform 0.3.13 (SDK API v1).

- `agentlab.Client`: API token authentication, HTTPS by default with a CA bundle (`verify=`,
  `AGENTLAB_CA_BUNDLE`), refusal of plain HTTP to other machines (`allow_insecure=`), SDK API version check,
  low-level `request` / `get` / `post` / `patch` / `delete` / `paginate`.
- Resources: LLM and Embedding entries, MCP servers, LLM Judgers (full CRUD); Agents (create through the wizard's
  checks, dry run, configure, lifecycle, rebuild, unpause, remove container, delete) and Host Node commands;
  datasets (sample files, append / replace, manifest import); Baselines (read-only); topologies (members, links);
  tasks (submit single or collaborative, wait, replay, export, import).
- `agentlab.replay`: `Replay` with an offline HTML view (`show()`, `to_html()`, `save()`), in English or Chinese (`lang=`) with an in-page EN / 中文 switch.
- `agentlab.plugins`: `BaseAgent`, `LLM`, `Embedding`, `Memory`, `AgentConfig`, `Controller`, `Job` with
  `files()`, `register()`, `unregister()`; `lab.plugins.list / mount / unmount`.
- Experiments and runs: datasets, Baselines, scoring, Baseline configuration, configuration check, saved runs,
  run controls, archive, reuse, configuration export / import, results as rows or DataFrames, saved analyses,
  experiment packages (export; import in replay or reproduce mode).
- `agentlab.analysis`: `correct_of`, `correct_count`, `accuracy`, `wilson`, `paired`, `pivot`, `group_by`.
- Exceptions: `AgentLabError`, `ValidationError`, `AuthenticationError`, `PermissionDenied`, `NotFound`,
  `Conflict`, `IncompatiblePlatform`.
