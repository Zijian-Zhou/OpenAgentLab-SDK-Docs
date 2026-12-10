"""09 Experiments and runs: create, configure, bind datasets / Baselines / scoring, check, create and control runs, reuse, export / import configuration, archive.
09 实验与运行：新建、配置、绑定数据集 / Baseline / 评分、检查配置、新建并控制运行、复用、导出 / 导入配置、归档。

Covers / 覆盖 lab.experiments：list / get / create / update / delete、add_datasets / remove_datasets、add_baselines /
remove_baselines、bind_scoring、baseline_config / configure_baseline、check（含 decision="force" / "unify"）、
runs / create_runs / start_runs、archive / unarchive、reuse、export_config / import_config；
and lab.runs / 以及 lab.runs：get / start / pause / resume / cancel / retry_failed / rescore / delete / wait。
Result tables and analysis: see 10_results_analysis.py. / 结果表与分析见 10_results_analysis.py。
Scopes: experiments:read, baselines:read, datasets:read; --apply needs experiments:write (experiment manager).
需要的 scope：experiments:read、baselines:read、datasets:read；--apply 需要 experiments:write（实验管理员）。
--apply: creates sdk-example-exp (--limit samples, default 2), saves and starts runs (LLM calls), then deletes it and
  the reused / imported sdk-example-exp-reuse, sdk-example-exp-imported. --keep keeps them for 10 and 11.
--apply：新建 sdk-example-exp（--limit 条样本，默认 2），保存并启动运行（消耗 LLM 调用），最后删除它与
  复用 / 导入出来的 sdk-example-exp-reuse、sdk-example-exp-imported。加 --keep 保留以便 10、11 使用。
"""

from _common import PREFIX, agentlab, connect, names, parser, show, skipped


def main():
    ap = parser(__doc__)
    ap.add_argument("--dataset", help="dataset name (for --apply) / 数据集名称（--apply 需要）")
    ap.add_argument("--baseline", action="append", default=[], help="Baseline name, repeatable (for --apply) / Baseline 名称，可重复（--apply 需要）")
    ap.add_argument("--entry-agent", help="entry Agent (set in every Baseline configuration) / 入口 Agent（写入每个 Baseline 的配置）")
    ap.add_argument("--mas", help="topology name (set in every Baseline configuration) / 拓扑名称（写入每个 Baseline 的配置）")
    ap.add_argument("--scoring", nargs="*", help="scoring methods (first = main), bound to --dataset / 评分方法（第一个为主方法），绑定到 --dataset")
    ap.add_argument("--unify", nargs=2, metavar=("PARAM", "VALUE"), help="unify one parameter in the check, e.g. params.max_depth 1 / 检查配置时统一一个参数")
    ap.add_argument("--limit", type=int, default=2)
    ap.add_argument("--wait", action="store_true", help="wait for the run to end (may take long) / 等待运行结束（可能很久）")
    ap.add_argument("--keep", action="store_true", help="keep the example experiments / 不删除示例实验")
    args = ap.parse_args()
    lab = connect()

    experiments = lab.experiments.list()
    print("Experiments / 实验:", names(experiments))
    if experiments:
        key = experiments[0]["id"]
        show("experiments.get", lab.experiments.get(key))
        show("check (check configuration / 检查配置)", lab.experiments.check(key))
        print("Runs / 运行:", [(r.get("id"), r.get("status")) for r in lab.experiments.runs(key)])
        show("export_config (export configuration / 导出配置)", lab.experiments.export_config(key))

    if not args.apply:
        skipped("create / configure / run / reuse / delete experiment / 新建、配置、运行、复用、删除实验")
        return
    if not (args.dataset and args.baseline):
        print("--apply needs --dataset and at least one --baseline / --apply 需要 --dataset 与至少一个 --baseline")
        return
    name, made = f"{PREFIX}exp", []
    exp = lab.experiments.create(name, description="open-agentlab 示例，可删除", datasets=[args.dataset],
                                 baselines=args.baseline[:1])
    made.append(exp["id"])
    try:
        lab.experiments.update(name, description="open-agentlab 示例（已修改）", max_parallel_tasks=2)
        if args.baseline[1:]:
            lab.experiments.add_baselines(name, *args.baseline[1:])
        extra = [d for d in names(lab.datasets.list()) if d != args.dataset][:1]
        if extra:                                    # add then remove, to show both / 加入再移除，演示 add / remove
            lab.experiments.add_datasets(name, *extra)
            lab.experiments.remove_datasets(name, *extra)
        if args.scoring:
            show("bind_scoring", lab.experiments.bind_scoring(name, args.dataset, args.scoring))

        values = {k: v for k, v in (("entry_agent", args.entry_agent), ("mas", args.mas)) if v}
        for baseline in args.baseline:
            show(f"baseline_config({baseline})", lab.experiments.baseline_config(name, baseline))
            if values:  # PATCH: only these values; replace=True PUTs the whole config / 只改给出的值；replace=True 整份 PUT
                lab.experiments.configure_baseline(name, baseline, **values)

        state = lab.experiments.check(name)
        show("check", state)
        if args.unify:
            param, value = args.unify
            show("check(unify)", lab.experiments.check(name, decision="unify", values={param: value}))
        elif state.get("differences"):
            show("check(force)", lab.experiments.check(name, decision="force"))   # keep the differences / 保留差异

        # one run from the new-run form: a saved run that never started can be deleted, or started alone
            # 新建运行表单的单条运行：保存后从未启动的运行可以删除；也可单独 start
        if args.entry_agent:
            single = lab.experiments.create_runs(name, datasets=[args.dataset], entry_agent=args.entry_agent,
                                                 mode="single", limit=1, seed=7)
            for run in single.get("runs", []):
                lab.runs.delete(run["id"])
                print("Deleted unstarted run / 删除未启动的运行", run["id"])

        batch = lab.experiments.create_runs(name, baselines=args.baseline, datasets=[args.dataset],
                                            limit=args.limit, seed=7, trials=1)
        show("create_runs (Baseline x dataset / Baseline × 数据集)", batch)
        show("start_runs", lab.experiments.start_runs(name))
        runs = [run["id"] for run in batch.get("runs", [])]
        if runs:
            first = runs[0]
            for action in (lab.runs.pause, lab.runs.resume):
                try:
                    print(action.__name__, action(first).get("status"))
                except agentlab.Conflict as exc:   # e.g. the run has ended / 运行已结束等状态
                    print(action.__name__, "refused / 被拒:", exc)
            if args.wait:
                done = lab.runs.wait(first, interval=10)
                print("Ended / 结束:", done.get("status"), done.get("metrics"))
                for action in (lab.runs.retry_failed, lab.runs.rescore):
                    try:
                        print(action.__name__, action(first))
                    except agentlab.AgentLabError as exc:
                        print(action.__name__, "refused / 被拒:", exc)
            for run in runs[1 if args.wait else 0:]:
                try:
                    lab.runs.cancel(run)
                    print("Cancelled run / 取消运行", run, lab.runs.get(run).get("status"))
                except agentlab.Conflict as exc:
                    print("cancel refused / 被拒:", exc)
            # lab.runs.start(run_id) starts one saved run / 单独启动一个已保存的运行

        reused = lab.experiments.reuse(name, name=f"{PREFIX}exp-reuse")     # reuse: a new experiment, same configuration / 复用：同配置的新实验
        made.append(reused["id"])
        imported = lab.experiments.import_config(lab.experiments.export_config(name), name=f"{PREFIX}exp-imported")
        made.append(imported["id"])
        lab.experiments.archive(name)
        try:
            lab.experiments.update(name, description="changed after archiving / 归档后修改")
        except agentlab.Conflict as exc:
            print("An archived experiment refuses changes / 归档的实验拒绝修改:", exc)
        lab.experiments.unarchive(name)
    finally:
        if args.keep:
            print("Kept experiments / 保留实验:", made)
        else:
            for key in reversed(made):
                try:
                    lab.experiments.delete(key)
                    print("Deleted experiment / 已删除实验", key)
                except agentlab.AgentLabError as exc:
                    print("Deleting experiment / 删除实验", key, "failed / 失败:", exc)


if __name__ == "__main__":
    main()
