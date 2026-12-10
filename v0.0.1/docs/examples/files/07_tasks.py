"""07 Tasks: list (roots / by Agent / by status) / get / replay (data and view), submit a single or collaborative task and wait.
07 任务：list（根任务 / 按 Agent / 按状态）/ get / replay（回放数据与可视化）、提交单 Agent 任务或协同任务并等待结果。

Tasks go to the entry Agent by the same path as experiment samples; the record appears once the Agent reports it,
and lab.tasks.wait waits for it to appear and end. Task export / import: see 11_export_import.py.
提交与实验样本走同一路径发给入口 Agent；任务记录在 Agent 上报后才出现，lab.tasks.wait 会等它出现并结束。
任务导出 / 导入见 11_export_import.py。
tasks.replay asks the task's Agent for the replay (imported tasks: the stored one); Agent unavailable: 502 replay_unavailable.
tasks.replay 向任务的执行 Agent 获取回放数据（导入的任务用包内保存的回放）；Agent 不可用时为 502 replay_unavailable。
--show: writes the replay as an offline HTML page (topology, message flow, logs) and opens it; --task-id picks the task.
--show：把回放生成为离线 HTML 页面（拓扑、消息流、日志）并用浏览器打开；--task-id 指定任务（默认最近的根任务）。
Scopes: tasks:read; --apply needs tasks:write (experiment manager).
需要的 scope：tasks:read；--apply 需要 tasks:write（实验管理员）。
--apply: sends a small arithmetic task to --agent (uses its LLM calls); with --mas it is collaborative.
--apply：向 --agent 提交一个小算术题（消耗该 Agent 的 LLM 调用）；加 --mas 则为协同任务。
"""

from _common import agentlab, connect, parser, show, skipped  # _common finds agentlab (installed or ../src) / 已安装或 ../src


def main():
    ap = parser(__doc__)
    ap.add_argument("--agent", help="entry Agent name / 入口 Agent 名称")
    ap.add_argument("--mas", help="optional topology name (collaborative) / 可选：拓扑名称（协同模式）")
    ap.add_argument("--strategy", help="optional strategy, e.g. custom:<controller> / 可选：协同策略，例如 custom:<controller>")
    ap.add_argument("--task", default="What is 17 * 23? Answer with the number only.")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--task-id", help="replay this task (default: the latest root task) / 回放这个任务（默认最近的根任务）")
    ap.add_argument("--show", action="store_true", help="write the replay HTML page and open it in the browser / 生成回放的 HTML 页面并在浏览器中打开")
    args = ap.parse_args()
    lab = connect()

    roots = lab.tasks.list(roots=True, agent=args.agent)
    print(f"Root tasks / 根任务: {len(roots)}; running / 运行中:", len(lab.tasks.list(status="running")))
    if roots:
        show("tasks.get", lab.tasks.get(roots[0]["id"]))
    task_id = args.task_id or (roots[0]["id"] if roots else None)
    if task_id:
        try:
            replay = lab.tasks.replay(task_id)
        except agentlab.AgentLabError as exc:  # e.g. 502 replay_unavailable: the Agent is offline / 例如 Agent 离线
            print("tasks.replay unavailable / 不可用:", exc)
        else:
            print(f"Replay / 回放: {len(replay.get('observations') or [])} Observations, "
                  f"{len(replay.get('tasks') or [])} tasks in the tree / 父子任务, Agent {replay.get('agent')}")
            if args.show:
                print("Replay page / 回放页面:", replay.show())
    else:
        print("No task, tasks.replay skipped / 没有任务，跳过 tasks.replay")

    if not args.apply:
        skipped("submit a task / 提交任务")
        return
    if not args.agent:
        print("--apply needs --agent / --apply 需要 --agent")
        return
    if args.mas:
        sent = lab.tasks.submit(args.agent, args.task, mas=args.mas, strategy=args.strategy,
                                params={"max_depth": 1}, controller_params={})
    else:
        sent = lab.tasks.submit(args.agent, args.task)
    show("tasks.submit", sent)
    done = lab.tasks.wait(sent["task_id"], timeout=args.timeout)
    print("Status / 状态:", done.get("status"))
    print("Conclusion / 结论:", done.get("conclusion"))


if __name__ == "__main__":
    main()
