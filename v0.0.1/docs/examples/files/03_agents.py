"""03 Agents: list / get / config, check before creating (dry run), create, configure, start / stop / restart, rebuild, remove container, delete.
03 Agent：list / get / config、新建前检查（dry run）、新建、配置、启动 / 停止 / 重启、重建、移除容器、删除。

Host Node work is asynchronous: create / start / stop / restart / rebuild / remove_container return a command;
lab.commands.wait(command) waits for it (lab.commands.get(command) reads its state once).
Host Node 上的工作是异步的：上述操作返回一个命令，用 lab.commands.wait(command) 等它结束（get 查一次状态）。
agents.unpause (resume an Agent paused by a reproduce import): see 11_export_import.py.
agents.unpause（复现导入后恢复暂停的 Agent）见 11_export_import.py。
Scopes: agents:read; the check and --apply need agents:write (experiment manager); --llm by entry needs llms:read.
需要的 scope：agents:read；检查与 --apply 需要 agents:write（实验管理员）；--llm 引用 LLM 条目需 llms:read。
--apply: creates sdk-example-agent on --host, runs its lifecycle, then deletes it (a few minutes of Host Node use).
--apply：在 --host 上新建 sdk-example-agent，走一遍生命周期后删除（会占用 Host Node 资源几分钟）。
"""

from _common import PREFIX, connect, names, parser, show, skipped


def main():
    ap = parser(__doc__)
    ap.add_argument("--host", help="Host Node name (for the check and --apply) / Host Node 名称（检查与 --apply 需要）")
    ap.add_argument("--llm", help="LLM entry (id or name) / LLM 条目（id 或名称）")
    ap.add_argument("--base-agent", default="agentlab", help="BaseAgent (default agentlab) / BaseAgent（默认 agentlab）")
    ap.add_argument("--port", type=int, help="optional Agent port / 可选：Agent 端口")
    args = ap.parse_args()
    lab = connect()

    agents = lab.agents.list()
    print("Agents / Agent:", [(a.get("name"), a.get("status")) for a in agents])
    print("Retired / 已退役:", names(lab.agents.list(retired=True)))
    if agents:
        name = agents[0]["name"]
        show(f"agents.get({name})", lab.agents.get(name))
        show(f"agents.config({name}) (secrets masked / 密钥已掩码)", lab.agents.config(name))

    if not (args.host and args.llm):
        print("No --host / --llm: check and lifecycle skipped / 未给 --host / --llm：跳过新建前检查与生命周期演示")
        return
    name = f"{PREFIX}agent"
    options = {"port": args.port} if args.port else {}
    # the new-Agent wizard's checks; a dry run builds nothing and returns the checked (masked) configuration
    # 与「新建 Agent」向导相同的检查，dry run 不建容器，返回检查后的（掩码）配置
    show("agents.check (dry run)", lab.agents.check(name, args.host, args.llm, args.base_agent, **options))

    if not args.apply:
        skipped("create / configure / start-stop / rebuild / remove container / delete Agent / 新建、配置、启停、重建、移除容器、删除 Agent")
        return
    made = lab.agents.create(name, args.host, args.llm, args.base_agent,
                             config={"agent": {"description": "open-agentlab 示例 Agent"}}, **options)
    try:
        print("Command / 命令:", lab.commands.get(made["command"]))
        print("Created / 新建:", lab.commands.wait(made["command"]).get("status"))

        for action in (lab.agents.stop, lab.agents.start, lab.agents.restart):
            print(action.__name__, lab.commands.wait(action(name)).get("status"))

        cfg = lab.agents.config(name)["config"]        # masked secrets sent back keep their values / 掩码的密钥原样传回即保留原值
        cfg.setdefault("agent", {})["description"] = "open-agentlab 示例 Agent（已修改）"
        show("agents.configure (new version, container rebuilt / 新配置版本，会重建容器)", lab.agents.configure(name, cfg, notes="sdk example"))

        print("rebuild", lab.commands.wait(lab.agents.rebuild(name)).get("status"))   # rebuild(name, image=...) switches the image / 换镜像
        print("remove_container", lab.commands.wait(lab.agents.remove_container(name)).get("status"))
    finally:
        lab.agents.delete(name)                        # record, container and data folder / Agent 记录、容器与数据目录
        print("Deleted / 已删除", name)


if __name__ == "__main__":
    main()
