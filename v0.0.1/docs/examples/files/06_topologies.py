"""06 MAS topologies: list / get, create, links (link / set_link / unlink), change members, delete (recycle bin).
06 MAS 拓扑：list / get、新建、连接（link / set_link / unlink）、修改成员、删除（进回收站）。

Scopes: topologies:read; --apply needs topologies:write (experiment manager).
需要的 scope：topologies:read；--apply 需要 topologies:write（实验管理员）。
--apply: creates the star topology sdk-example-topology from existing Agents, links it, changes members, deletes it.
--apply：用已有的 Agent 新建星形拓扑 sdk-example-topology，连线、修改成员后删除。
  --coordinator the coordinator Agent, --members the other members (at least 1).
  --coordinator 协调者 Agent，--members 其余成员（至少 1 个）。
"""

from _common import PREFIX, connect, names, parser, show, skipped


def main():
    ap = parser(__doc__)
    ap.add_argument("--coordinator", help="coordinator Agent name / 协调者 Agent 名称")
    ap.add_argument("--members", nargs="*", default=[], help="member Agent names / 成员 Agent 名称")
    args = ap.parse_args()
    lab = connect()

    topologies = lab.topologies.list()
    print("Topologies / 拓扑:", names(topologies))
    if topologies:
        show("topologies.get", lab.topologies.get(topologies[0]["id"]))

    if not args.apply:
        skipped("create / link / update / delete topology / 新建、连线、修改、删除拓扑")
        return
    if not (args.coordinator and args.members):
        print("--apply needs --coordinator and --members / --apply 需要 --coordinator 与 --members")
        return
    team = lab.topologies.create(f"{PREFIX}topology", "star", coordinator=args.coordinator,
                                 agents=[args.coordinator, *args.members], description="open-agentlab 示例，可删除")
    try:
        show("topologies.create", team)
        linked = lab.topologies.link(team["id"], args.coordinator, args.members, bidirectional=True)
        show("link（created / skipped / rejected）", linked)
        created = [item for item in linked.get("created", []) if isinstance(item, dict) and "id" in item]
        if created:
            link_id = created[0]["id"]
            show("set_link(enabled=False)", lab.topologies.set_link(team["id"], link_id, enabled=False))
            lab.topologies.unlink(team["id"], link_id)
            print("unlink", link_id)
        # agents= makes the members exactly these / agents= 让成员恰好变成这些
        show("topologies.update", lab.topologies.update(team["id"], description="已修改",
                                                        agents=[args.coordinator, args.members[0]]))
    finally:
        lab.topologies.delete(team["id"])
        print("Deleted (recycle bin; restore or purge on the page) / 已删除（进回收站，可在页面恢复或彻底删除）")


if __name__ == "__main__":
    main()
