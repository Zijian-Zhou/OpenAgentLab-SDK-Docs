"""11 Export / import: experiment and task packages (.zip), imported in replay mode (read-only) or reproduce mode (Agents rebuilt on a Host Node, paused).
11 导出 / 导入：实验包与任务包（.zip），导入为回放模式（只读）或复现模式（在 Host Node 上重建 Agent，暂停）。

Covers / 覆盖：lab.experiments.export(key, path, replays=)、lab.tasks.export、lab.experiments.import_package(mode=
"replay" / "reproduce", name=, mount=, host=)、lab.tasks.import_package、lab.agents.unpause / configure（补 Key）。
Packages hold no keys / passwords; after a reproduce import the missing keys are listed in notes; fill them in the
Agent configuration (placeholder "sk-...").
包不含任何 Key / 密码；复现导入后缺少的 Key 列在返回的 notes 中，在 Agent 配置里补上（占位 "sk-..."）。
Scopes: export experiments:export; import experiments:write / tasks:write; reproduce also agents:write.
需要的 scope：导出 experiments:export；导入 experiments:write / tasks:write；复现还需 agents:write。
Exports only read (local files); imports need --apply:
导出只读（写本地文件）；--apply 才导入：
  replay import sdk-example-replay (read-only: changes raise Conflict), deleted at the end;
  回放导入 sdk-example-replay（演示只读：修改会 Conflict），结束后删除；
  with --host, also a reproduce import sdk-example-reproduce (paused Agent containers on that Host; the example
  deletes the experiment record, but clean up the new Agents / topologies by the notes, on the pages or with 03);
  --host 给出时再复现导入 sdk-example-reproduce（会在该 Host 上新建暂停的 Agent 容器；
  示例删除实验记录，但新建的 Agent / 拓扑需按 notes 在页面或 03 示例中清理）；
  --unpause AGENT resumes a reproduced, paused Agent. Imported task trees (read-only) have no SDK delete call yet:
  delete them on the page.
  --unpause AGENT 恢复一个复现出来的暂停 Agent。导入的任务树（只读回放）SDK 暂无删除接口，需在页面删除。
"""

import os

from _common import PREFIX, agentlab, connect, parser, show, skipped


def main():
    ap = parser(__doc__)
    ap.add_argument("--experiment", help="experiment to export (id or name) / 要导出的实验（id 或名称）")
    ap.add_argument("--task", help="task id to export (a subtask exports its root's tree) / 要导出的任务 ID（子任务会导出其根任务的整棵树）")
    ap.add_argument("--out", default=".", help="output folder (default: current) / 导出目录（默认当前目录）")
    ap.add_argument("--no-replays", action="store_true", help="do not fetch replays from the Agents (faster) / 导出时不向 Agent 取回放（更快）")
    ap.add_argument("--mount", action="store_true", help="replay import also mounts the package's plugins / 回放导入时同时挂载包中的插件")
    ap.add_argument("--host", help="Host Node for the reproduce import / 复现导入的 Host Node")
    ap.add_argument("--unpause", help="resume a reproduced, paused Agent / 恢复复现出来的暂停 Agent")
    args = ap.parse_args()
    lab = connect()
    os.makedirs(args.out, exist_ok=True)

    exp_zip = task_zip = None
    if args.experiment:
        exp_zip = lab.experiments.export(args.experiment, os.path.join(args.out, f"{PREFIX}experiment.zip"),
                                         replays=not args.no_replays)
        print("Experiment package / 实验包:", exp_zip, os.path.getsize(exp_zip), "bytes / 字节")
    if args.task:
        task_zip = lab.tasks.export(args.task, os.path.join(args.out, f"{PREFIX}task.zip"))
        print("Task package / 任务包:", task_zip, os.path.getsize(task_zip), "bytes / 字节")
    if not (exp_zip or task_zip):
        print("Give --experiment and / or --task to export / 给出 --experiment 和 / 或 --task 以导出")
        return

    if not args.apply:
        skipped("import (replay / reproduce / task) / 导入（回放 / 复现 / 任务）")
        return
    made = []
    try:
        if exp_zip:
            replay = lab.experiments.import_package(exp_zip, mode="replay", name=f"{PREFIX}replay", mount=args.mount)
            made.append(replay["id"])
            show("replay import notes / 回放导入 notes", replay.get("notes"))
            try:
                lab.experiments.update(replay["id"], description="a replay experiment cannot change / 回放实验不能修改")
            except agentlab.Conflict as exc:
                print("Replay experiment is read-only / 回放实验只读:", exc.code, exc)
            if args.host:
                reproduced = lab.experiments.import_package(exp_zip, mode="reproduce", name=f"{PREFIX}reproduce",
                                                            host=args.host)
                made.append(reproduced["id"])
                show("reproduce import notes (renames, missing keys) / 复现导入 notes（改名、缺少的 Key）", reproduced.get("notes"))
        if args.unpause:
            # option 1: fill in the key, then configure (rebuilt and running) / 方式一：补上 Key 后 configure（重建容器并运行）：
            #   cfg = lab.agents.config(AGENT)["config"]; cfg["llm"]["sk"] = "sk-..."; lab.agents.configure(AGENT, cfg)
            # option 2: resume as it is / 方式二：按现状恢复
            print("unpause", lab.commands.wait(lab.agents.unpause(args.unpause)).get("status"))
        if task_zip:
            show("task import (read-only replay) / 任务导入（只读回放）", lab.tasks.import_package(task_zip))
    finally:
        for key in reversed(made):
            try:
                lab.experiments.delete(key)
                print("Deleted imported experiment / 已删除导入的实验", key)
            except agentlab.AgentLabError as exc:
                print("Deleting / 删除", key, "failed / 失败:", exc)


if __name__ == "__main__":
    main()
