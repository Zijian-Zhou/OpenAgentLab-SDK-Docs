# 配置文件

SDK 中接受配置（`dict`）的地方，都可以改为传入 JSON 文件路径。配置可以和脚本放在一起，纳入版本管理。Key 与密码不写进文件，
而是取自环境变量。

各种场景的现成文件见[配置模板](templates.md)，可复制或下载。

## 可以使用文件的地方

| 调用 | 文件参数 | 也可写成 `.json` 路径的其他 dict 选项 |
|---|---|---|
| `lab.llms.create` / `update` | `from_file=` | — |
| `lab.embeddings.create` / `update` | `from_file=` | `params` |
| `lab.mcp.create` / `update` | `from_file=` | `headers` |
| `lab.judgers.create` / `update` | `from_file=` | — |
| `lab.agents.create` / `check` | `from_file=` | `config`、`base_agent_params`、`memory` |
| `lab.agents.configure(key, config)` | `config` | — |
| `lab.topologies.create` / `update` | `from_file=` | — |
| `lab.tasks.submit` | `from_file=` | `params`、`controller_params` |
| `lab.experiments.create` / `update` | `from_file=`（或 `create("experiment.json")`） | — |
| `lab.experiments.configure_baseline` | `values=` | `params`、`controller_params` |
| `lab.experiments.check(..., values=)` | `values` | — |
| `lab.experiments.create_runs` | `from_file=` | `params`、`controller_params`、`memory_params`、`memory_security_config` |
| `lab.experiments.import_config(config)` | `config` | — |

对于 LLM、Embedding、MCP、Judger 条目与实验，`from_file` 也是第一个位置参数（`update` 中位于键之后）：
`lab.llms.create("llm.json")`、`lab.llms.update("my-llm", "llm.json")`、`lab.experiments.create("experiment.json")`。
其他调用请用关键字传入。

## 参数优先于文件

字段来自文件；调用时给出的关键字参数会替换文件中的同名字段。同一个文件可以用于多条记录：

```python
lab.llms.create(from_file="llm.json")                                   # 与文件相同
lab.llms.create(from_file="llm.json", name="my-llm-cold", temperature=0)  # 相同，但改了两个字段
lab.agents.create("Solver-2", from_file="agent.json", port=9302)         # 名称与端口来自调用
```

## 文件规则

- **UTF-8 JSON**（可带 BOM），顶层为对象。
- **注释**：键为 `"//"`（或以 `//` 开头）的条目在各层都会被去掉，可用来说明文件的用途。
- **环境变量**：字符串中的 `"${NAME}"` 会替换为环境变量 `NAME` 的值，在较长的字符串中也是如此（`"Bearer ${MCP_TOKEN}"`）。
  变量未设置时报错，不会替换为空值。`$${` 表示字面量 `${`。只展开从文件读取的值，代码中给出的 dict 原样发送。
- **路径**：以 `.json` 结尾的 `str` 按文件读取；`pathlib.Path`（任何 `os.PathLike`）总是按文件读取。
  文件*内部*的相对路径（如 `agent.json` 中的 `"config": "agent-config.json"`）相对于该文件所在目录。
- **错误**（`AgentLabError`）会指出文件及问题：文件不存在、JSON 无效（含行号与列号）、顶层不是对象，或缺少环境变量（含使用它的键）。

```json title="llm.json"
{
  "//": "示例 LLM 条目",
  "provider": "deepseek",
  "model_name": "deepseek-chat",
  "url": "https://api.deepseek.com/v1",
  "api_key": "${DEEPSEEK_API_KEY}"
}
```

=== "Bash"

    ```bash
    export DEEPSEEK_API_KEY=...        # 在 shell 中设置，不写进文件
    ```

=== "PowerShell"

    ```powershell
    $env:DEEPSEEK_API_KEY = "..."      # 在 shell 中设置，不写进文件
    ```

```python
lab.llms.create(from_file="llm.json")
```

!!! warning "密钥"
    文件很容易被提交或分享出去。Key、Token 与密码请写成 `${NAME}`。由 SDK 保存的配置（见下文）中的密钥已由平台掩码；
    原样发回掩码值时，平台保留已存储的值。

## 保存、修改、写回

以下两个调用会把配置写入文件，写出的文件可以直接读回：

```python
lab.agents.config("Solver", path="solver.json")      # Agent 的完整配置（密钥已掩码）
# ……修改 solver.json……
lab.agents.configure("Solver", "solver.json", notes="tuned")   # 新的配置版本；掩码密钥保留原值

lab.experiments.export_config("demo", path="demo.json")        # 导出配置
lab.experiments.import_config("demo.json", name="demo-copy")   # 导入配置
```

## 在自己的代码中使用

`agentlab.configfile` 是公开模块：

| 函数 | 返回 |
|---|---|
| `configfile.read(path)` | 文件内容（`dict`）：去掉注释，填入 `${NAME}`。 |
| `configfile.load(value)` | `dict` 原样返回，路径则读取文件，`None` 返回 `{}`。 |
| `configfile.is_file(value)` | `value` 是否为 JSON 文件路径。 |

```python
from agentlab import configfile
settings = configfile.read("runs.json")
for limit in (20, 50, 100):
    lab.experiments.create_runs("demo", **{**settings, "limit": limit})
```
