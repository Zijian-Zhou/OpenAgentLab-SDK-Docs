# Quick start

This page connects to a platform, looks around, sends one task and reads one experiment's results. It assumes the
SDK is [installed](installation.md) and you have an API token and the Registry CA file.

## 1. Provide the connection

Keep the token out of your code and out of version control: put it in environment variables.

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

## 2. Connect

```python
import agentlab

lab = agentlab.Client()      # reads AGENTLAB_URL / AGENTLAB_TOKEN / AGENTLAB_CA_BUNDLE
print(lab)                   # <agentlab.Client https://agentlab.example.com:8444>
print(lab.info())            # {"platform": "0.3.13", "api": 1, "scopes": {...}}
print(lab.me())              # {"user", "role", "token", "scopes"}
```

The constructor calls `info()` and raises `IncompatiblePlatform` if the platform speaks an SDK API this SDK does
not support. The same connection with explicit arguments:

```python
lab = agentlab.Client("https://agentlab.example.com:8444", token="alk_...",
                      verify="agentlab-registry-ca.pem")
```

## 3. Look around

Records are plain `dict`s; list methods fetch every page for you.

```python
for agent in lab.agents.list():
    print(agent["name"], agent["status"])
print([llm["name"] for llm in lab.llms.list()])
print([ds["name"] for ds in lab.datasets.list()])
print([b["name"] for b in lab.baselines.list()])
```

## 4. Send a task and see its replay

```python
sent = lab.tasks.submit("Solver", "What is 17 * 23?")     # an existing Agent's name
task = lab.tasks.wait(sent["task_id"])                     # polls until the task has ended
print(task["status"], task["conclusion"])

replay = lab.tasks.replay(sent["task_id"])
replay.show()                                              # an offline HTML page, opened in the browser
```

## 5. Read an experiment's results

```python
from agentlab import analysis

rows = lab.experiments.results("demo")                     # one row per run, metrics flattened
print(analysis.pivot(rows, "accuracy", index="baseline", columns="dataset"))
```

## 6. Handle errors

```python
try:
    lab.llms.get("no-such-llm")
except agentlab.NotFound as exc:
    print(exc.status, exc.code, exc.message)
except agentlab.PermissionDenied:
    print("the token lacks llms:read")
```

Next: [Configuration & connection](configuration.md) for every client option, or the guides for each area.
