# 快速开始

本页演示如何连接平台、查看资源、发送一个任务，并读取一个实验的结果。前提是已[安装](installation.md) SDK，
并已拿到 API Token 与 Registry CA 文件。

## 1. 提供连接信息

不要把 Token 写进代码或提交到版本库，而是放在环境变量中：

=== "bash"

    ```bash
    export AGENTLAB_URL=https://agentlab.example.com:8444
    export AGENTLAB_TOKEN=alk_...
    export AGENTLAB_CA_BUNDLE=./agentlab-registry-ca.pem
    ```

=== "PowerShell"

    ```powershell
    $env:AGENTLAB_URL = "https://agentlab.example.com:8444"
    $env:AGENTLAB_TOKEN = "alk_..."
    $env:AGENTLAB_CA_BUNDLE = ".\agentlab-registry-ca.pem"
    ```

## 2. 连接

```python
import agentlab

lab = agentlab.Client()      # 读取 AGENTLAB_URL / AGENTLAB_TOKEN / AGENTLAB_CA_BUNDLE
print(lab)                   # <agentlab.Client https://agentlab.example.com:8444>
print(lab.info())            # {"platform": "0.3.13", "api": 1, "scopes": {...}}
print(lab.me())              # {"user", "role", "token", "scopes"}
```

构造 `Client` 时会调用 `info()`；如果平台使用的 SDK API 版本不受本 SDK 支持，将抛出 `IncompatiblePlatform`。
等价的显式写法：

```python
lab = agentlab.Client("https://agentlab.example.com:8444", token="alk_...",
                      verify="agentlab-registry-ca.pem")
```

## 3. 查看资源

记录均为普通 `dict`；列表方法会自动获取所有分页。

```python
for agent in lab.agents.list():
    print(agent["name"], agent["status"])
print([llm["name"] for llm in lab.llms.list()])
print([ds["name"] for ds in lab.datasets.list()])
print([b["name"] for b in lab.baselines.list()])
```

## 4. 发送任务并查看回放

```python
sent = lab.tasks.submit("Solver", "What is 17 * 23?")     # 一个已有 Agent 的名称
task = lab.tasks.wait(sent["task_id"])                     # 轮询直至任务结束
print(task["status"], task["conclusion"])

replay = lab.tasks.replay(sent["task_id"])
replay.show()                                              # 生成离线 HTML 页面并在浏览器中打开
```

## 5. 读取实验结果

```python
from agentlab import analysis

rows = lab.experiments.results("demo")                     # 每个运行一行，指标已扁平化
print(analysis.pivot(rows, "accuracy", index="baseline", columns="dataset"))
```

## 6. 处理错误

```python
try:
    lab.llms.get("no-such-llm")
except agentlab.NotFound as exc:
    print(exc.status, exc.code, exc.message)
except agentlab.PermissionDenied:
    print("Token 缺少 llms:read")
```

下一步：在[配置与连接](configuration.md)中查看 `Client` 的全部选项，或阅读各功能的使用指南。
