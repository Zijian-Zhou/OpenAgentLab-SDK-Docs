"""02 MCP servers and LLM Judgers: list / get / create / update / delete.
02 MCP 服务器与 LLM Judger：list / get / create / update / delete。

MCP headers are write-only: responses carry the header names only. A Judger refers to an LLM entry (id or name).
MCP 的请求头（headers）只写不读：返回值只含请求头名称。Judger 引用一个已有 LLM 条目（id 或名称）。
Scopes: mcp:read, judgers:read, llms:read; --apply also mcp:write, judgers:write.
需要的 scope：mcp:read、judgers:read、llms:read；--apply 还需要 mcp:write、judgers:write。
--apply: creates sdk-example-mcp and sdk-example-judger, changes them, then deletes them.
--apply：新建 sdk-example-mcp 与 sdk-example-judger，修改后删除。
"""

from _common import PREFIX, connect, names, parser, show, skipped

TEMPLATE = ("Task: {task}\nReference: {reference}\nAnswer: {answer}\nRubric: {rubric}\n"
            "Reply CORRECT or INCORRECT.")


def main():
    ap = parser(__doc__)
    ap.add_argument("--llm", help="LLM entry of the Judger (id or name; default: the first) / Judger 使用的 LLM 条目（id 或名称；默认第一个）")
    args = ap.parse_args()
    lab = connect()

    servers = lab.mcp.list()
    print("MCP servers / MCP 服务器:", names(servers))
    if servers:
        show("mcp.get", lab.mcp.get(servers[0]["name"]))
    judgers = lab.judgers.list()
    print("Judgers / Judger:", names(judgers))
    if judgers:
        show("judgers.get", lab.judgers.get(judgers[0]["id"]))

    if not args.apply:
        skipped("create / update / delete MCP servers and Judgers / 新建、修改、删除 MCP 服务器与 Judger")
        return
    server = judger = None
    try:
        server = lab.mcp.create(name=f"{PREFIX}mcp", url="https://mcp.example.invalid/sse",
                                headers={"Authorization": "Bearer <placeholder>"}, description="示例，可删除")
        show("mcp.create (header names only / headers 只返回名称)", server)
        show("mcp.update", lab.mcp.update(server["id"], description="open-agentlab 示例"))

        llm = args.llm or (lab.llms.list() or [{}])[0].get("name")
        if not llm:
            print("No LLM entry, Judger skipped / 没有 LLM 条目，跳过 Judger")
            return
        judger = lab.judgers.create(name=f"{PREFIX}judger", llm=llm, prompt_template=TEMPLATE,
                                    description="示例，可删除")
        show("judgers.create", judger)
        show("judgers.update", lab.judgers.update(judger["id"], description="open-agentlab 示例 Judger"))
    finally:
        if judger:
            lab.judgers.delete(judger["id"])
        if server:
            lab.mcp.delete(server["id"])
        print("Temporary entries removed / 已清理临时条目")


if __name__ == "__main__":
    main()
