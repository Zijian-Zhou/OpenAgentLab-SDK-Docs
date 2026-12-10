"""05 Baselines: read-only listing and viewing (lab.baselines has only list / get).
05 Baseline：只读列出与查看（SDK 中 lab.baselines 只有 list / get）。

A Baseline's configuration inside an experiment (configure_baseline / baseline_config): see 09_experiments.py;
new Baselines come from mounting controller / job plugins with a "baseline" section: see 08_plugins_register.py.
Baseline 在实验内的配置见 09_experiments.py；新增 Baseline 的方式是挂载带 "baseline" 段的控制器 / 作业插件，见 08。
Scopes: baselines:read; listing controller / job plugins needs plugins:read.
需要的 scope：baselines:read；列出控制器 / 作业插件需要 plugins:read。
Does not change the platform. / 不改变平台状态。
"""

from _common import connect, parser, show


def main():
    ap = parser(__doc__)
    ap.add_argument("name", nargs="?", help="Baseline to show (numeric id; default: the first) / 要查看的 Baseline（数字 id；默认第一个）")
    args = ap.parse_args()
    lab = connect()

    baselines = lab.baselines.list()
    for item in baselines:
        print(f"  {item.get('id')!s:>4}  {item.get('name')}  ({item.get('kind', '')})")
    key = args.name or (baselines[0]["id"] if baselines else None)
    if key is not None:
        show(f"baselines.get({key})", lab.baselines.get(key))
    try:
        plugins = lab.plugins.list()
        print("Controller plugins / 控制器插件:", [p.get("name") for p in plugins.get("controller", [])])
        print("Job plugins / 作业插件:", [p.get("name") for p in plugins.get("job", [])])
    except Exception as exc:  # no plugins:read / 没有 plugins:read
        print("plugins.list unavailable / 不可用:", exc)


if __name__ == "__main__":
    main()
