"""10 Results and analysis: result tables (or pandas DataFrames), run samples, agentlab.analysis, saved platform analyses.
10 结果与分析：结果表（可转 pandas DataFrame）、运行样本、agentlab.analysis 自定义分析、平台保存的分析。

Covers / 覆盖：lab.experiments.results(as_dataframe=)、lab.runs.get / items(status=, trial=, as_dataframe=)、
lab.experiments.analyze / analysis / analyses，以及 agentlab.analysis 的 correct_of、correct_count、accuracy、
wilson、paired（McNemar）、pivot、group_by。
--demo: no platform connection; agentlab.analysis on local data (no token needed).
--demo：不连接平台，用本地构造的数据演示 agentlab.analysis（无需 Token）。
Scopes: experiments:read, results:read; --apply (analyze, a new saved analysis) needs experiments:write.
需要的 scope：experiments:read、results:read；--apply（analyze，新建一次保存的分析）需要 experiments:write。
"""

from _common import agentlab, connect, parser, show, skipped

analysis = agentlab.analysis


def demo_data():
    rows = [{"baseline": "EoT", "dataset": "Mini", "accuracy": 0.6}, {"baseline": "EoT", "dataset": "Mini", "accuracy": 0.8},
            {"baseline": "GoA", "dataset": "Mini", "accuracy": 0.5}]
    grade = lambda bits: [{"index": i, "trial": 0, "score": {"correct": bool(b), "method": "exact"}} for i, b in enumerate(bits)]
    return rows, grade([1, 1, 0, 1, 0, 1, 1, 0]), grade([1, 0, 0, 1, 0, 0, 1, 1])


def analyse(rows, items_a, items_b, method=None):
    show("pivot(accuracy, baseline × dataset)", analysis.pivot(rows, "accuracy", index="baseline", columns="dataset"))
    show("pivot, max / 取最大值", analysis.pivot(rows, "accuracy", aggregate=max))
    print("correct_of(first / 第一条):", analysis.correct_of(items_a[0], method) if items_a else None)
    right, graded = analysis.correct_count(items_a, method)
    print(f"A: {right}/{graded} right / 正确, accuracy={analysis.accuracy(items_a, method)}, "
          f"95% Wilson={analysis.wilson(right, graded)}")
    print("By trial / 按 trial 分组:", {k: len(v) for k, v in analysis.group_by(items_a, "trial").items()})
    print("By correctness / 按是否正确分组:", {k: len(v) for k, v in analysis.group_by(items_a, analysis.correct_of).items()})
    if items_b:
        show("paired(A, B)（McNemar）", analysis.paired(items_a, items_b, method))


def main():
    ap = parser(__doc__)
    ap.add_argument("experiment", nargs="?", help="experiment id or name / 实验 id 或名称")
    ap.add_argument("--run-a", type=int, help="run A (default: the first in the table) / 运行 A（默认结果表中第一个）")
    ap.add_argument("--run-b", type=int, help="run B (paired comparison; default: the second) / 运行 B（成对比较；默认第二个）")
    ap.add_argument("--method", help="grade by one scoring method / 按某个评分方法判对错")
    ap.add_argument("--dataframe", action="store_true", help="also as pandas DataFrames (needs pandas) / 同时以 pandas DataFrame 返回（需 pandas）")
    ap.add_argument("--demo", action="store_true", help="offline demo, no platform connection / 离线演示，不连接平台")
    args = ap.parse_args()

    if args.demo:
        analyse(*demo_data())
        return
    if not args.experiment:
        ap.error("give an experiment (id or name), or use --demo / 给出实验（id 或名称），或用 --demo")
    lab = connect()
    rows = lab.experiments.results(args.experiment)
    for row in rows:
        print({k: row.get(k) for k in ("id", "status", "baseline", "dataset", "accuracy", "tokens.total")})
    if args.dataframe:
        try:
            print(lab.experiments.results(args.experiment, as_dataframe=True).head())
        except agentlab.AgentLabError as exc:      # no pandas: pip install open-agentlab[analysis] / 没装 pandas
            print(exc)

    ids = [row["id"] for row in rows]
    run_a = args.run_a or (ids[0] if ids else None)
    run_b = args.run_b or (ids[1] if len(ids) > 1 else None)
    if run_a is None:
        print("The experiment has no runs yet / 实验还没有运行")
        return
    show("runs.get", lab.runs.get(run_a))
    items_a = lab.runs.items(run_a)
    print(f"Run / 运行 {run_a}: {len(items_a)} samples / 条样本; completed trial 0 / 已完成的 trial 0:",
          len(lab.runs.items(run_a, status="completed", trial=0)))
    if args.dataframe:
        try:
            print(lab.runs.items(run_a, as_dataframe=True).head())
        except agentlab.AgentLabError as exc:
            print(exc)
    analyse(rows, items_a, lab.runs.items(run_b) if run_b else [], args.method)

    saved = lab.experiments.analyses(args.experiment)
    print("Saved analyses / 已保存的分析:", [a.get("id") for a in saved])
    if saved:
        show("analysis(latest / 最新)", lab.experiments.analysis(args.experiment))
        show(f"analysis(id={saved[0]['id']})", lab.experiments.analysis(args.experiment, saved[0]["id"]))
    if args.apply:
        show("analyze (experiment must be completed / 分析实验，需实验已完成)", lab.experiments.analyze(args.experiment))
    else:
        skipped("analyze (a new saved analysis / 新建一次保存的分析)")


if __name__ == "__main__":
    main()
