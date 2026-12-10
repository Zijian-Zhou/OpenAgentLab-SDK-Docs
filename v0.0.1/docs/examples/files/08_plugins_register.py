"""08 Custom plugins: describe <name>.conf.json + <name>.py with agentlab.plugins classes and mount them.
08 自定义插件：用 agentlab.plugins 的类描述 <name>.conf.json + <name>.py，并挂载到平台。

Kinds / 种类：Controller, Job, Memory, LLM, Embedding, BaseAgent, AgentConfig.
The .py runs on the Agent, written against the platform's base classes (from Controllers import Controller ...),
see plugins/sdk_example_vote.py. / .py 在 Agent 上运行，按平台的基类编写，见 plugins/sdk_example_vote.py。
Plugin names allow lower-case letters, digits and underscores only, hence sdk_example_vote (not sdk-example-).
插件名只能是小写字母、数字、下划线，所以示例名为 sdk_example_vote（不是 sdk-example-）。
Without --apply: builds and prints each plugin's files locally (Plugin.files(), offline), then lists the platform's plugins.
不加 --apply 时只在本机生成并打印各类插件要上传的文件（Plugin.files()，不联网），再列出平台上的插件。
Scopes: plugins:read; --apply needs plugins:mount (system administrators only).
需要的 scope：plugins:read；--apply 需要 plugins:mount（仅系统管理员）。
--apply: mounts the controller sdk_example_vote (register), lists it, unmounts it (unregister).
--apply：挂载控制器 sdk_example_vote（register），列出后卸载（unregister）。
  --as-baseline DATASET: the conf gets a "baseline" section, so it is listed as a Baseline (removed on unmount;
  unmounting is refused once it has runs).
  --as-baseline DATASET：conf 带 "baseline" 段，挂载后在 Baseline 列表中出现（卸载时一并移除；有运行后拒绝卸载）。
"""

import json

from _common import agentlab, connect, parser, show, skipped

plugins = agentlab.plugins


class SdkExampleVote(plugins.Controller):
    name = "sdk_example_vote"
    source = "plugins/sdk_example_vote.py"          # relative to this file / 相对于本文件
    conf = {"class": "SdkExampleVote", "label": "SDK 示例投票", "version": "1",
            "description": "open-agentlab 示例控制器，可删除", "dispatch": "same", "combine": "vote",
            "params": {"max_agents": 3}}


# The other kinds (described only, not mounted; point source to your own .py)
# 其余种类的写法（只演示描述，不挂载；source 指向你自己的 .py）
class MyLLM(plugins.LLM):
    name = "sdk_example_llm"
    conf = {"class": "MyLLM", "label": "示例 LLM 插件", "requirements": []}


class MyEmbedding(plugins.Embedding):
    name = "sdk_example_embedding"
    conf = {"class": "MyEmbedding", "label": "示例 Embedding 插件"}


class MyMemory(plugins.Memory):
    name = "sdk_example_memory"
    conf = {"class": "MyMemory", "label": "示例记忆策略"}


class MyBaseAgent(plugins.BaseAgent):
    name = "sdk_example_base_agent"
    conf = {"class": "MyBaseAgent", "label": "示例 BaseAgent"}


class MyAgentConfig(plugins.AgentConfig):
    name = "sdk_example_agent"
    conf = {"label": "示例 Agent 配置模板"}


class MyJob(plugins.Job):
    name = "sdk_example_job"
    conf = {"label": "示例作业", "repo": "https://example.invalid/repo.git", "commit": "<commit>",
            "image": "python:3.11-slim", "entry": "python /job/run.py", "params": {}}


def main():
    ap = parser(__doc__)
    ap.add_argument("--as-baseline", metavar="DATASET", help="mount as a Baseline (default dataset DATASET) / 挂载为 Baseline（默认数据集 DATASET）")
    args = ap.parse_args()

    for cls in (SdkExampleVote, MyLLM, MyEmbedding, MyMemory, MyBaseAgent, MyAgentConfig, MyJob):
        files = cls.files()                          # {"conf": (filename, bytes), "code": (filename, bytes)?}
        print(f"{cls.kind:<10} {cls.name:<24} -> {[name for name, _ in files.values()]}")
    print(json.loads(SdkExampleVote.files()["conf"][1]))

    lab = connect()
    show("plugins.list()", {kind: [p.get("name") for p in items] for kind, items in lab.plugins.list().items()})
    show("plugins.list('controller')", lab.plugins.list("controller"))

    if not args.apply:
        skipped("mount / unmount sdk_example_vote / 挂载、卸载 sdk_example_vote")
        return
    if args.as_baseline:
        SdkExampleVote.conf = {**SdkExampleVote.conf, "baseline": {"datasets": [args.as_baseline], "run": {}}}
    try:
        show("register", SdkExampleVote.register(lab))   # same name exists: register(lab, replace=True) / 同名已存在时替换
        # equivalent low-level call / 等价的底层调用:lab.plugins.mount("controller", SdkExampleVote.files(), replace=False)
        print("Mounted / 已挂载:", [p.get("name") for p in lab.plugins.list("controller").get("controller", [])])
    finally:
        try:
            SdkExampleVote.unregister(lab)               # = lab.plugins.unmount("controller", "sdk_example_vote")
            print("Unmounted / 已卸载 sdk_example_vote")
        except agentlab.NotFound:
            pass
        except agentlab.Conflict as exc:                 # its Baseline has runs / Baseline 已有运行
            print("Unmount refused / 卸载被拒:", exc)


if __name__ == "__main__":
    main()
