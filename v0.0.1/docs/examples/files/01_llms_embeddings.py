"""01 LLM and Embedding entries: list / get / create / update / delete.
01 LLM 与 Embedding 条目：list / get / create / update / delete。

API keys are write-only: pass api_key to create / update, it never comes back; clear_api_key=True removes it.
API Key 只写不读：create / update 时传 api_key，返回值中不会出现；clear_api_key=True 清空。
The key comes from AGENTLAB_EXAMPLE_LLM_KEY; unset: the placeholder "sk-..." (the entry is created, calls fail).
Key 从环境变量 AGENTLAB_EXAMPLE_LLM_KEY 读取，未设置时用占位 "sk-..."（条目能建，但调用不会成功）。
Scopes: llms:read; --apply also llms:write (and a system administrator).
需要的 scope：llms:read；--apply 还需要 llms:write（且持有人为系统管理员）。
--apply: creates sdk-example- LLM and Embedding entries, changes them, then deletes them.
--apply：新建 sdk-example- 前缀的 LLM 与 Embedding 条目，修改后删除。
"""

import os

from _common import PREFIX, connect, names, parser, show, skipped


def main():
    args = parser(__doc__).parse_args()
    lab = connect()

    llms = lab.llms.list()
    print("LLM entries / LLM 条目:", names(llms))
    print("Embedding entries / Embedding 条目:", names(lab.embeddings.list()))
    if llms:
        show(f"llms.get({llms[0]['id']})", lab.llms.get(llms[0]["id"]))   # get also takes the name / 也可以按名称 get

    if not args.apply:
        skipped("create / update / delete LLM and Embedding / 新建、修改、删除 LLM 与 Embedding")
        return
    key = os.environ.get("AGENTLAB_EXAMPLE_LLM_KEY", "sk-...")
    llm = emb = None
    try:
        llm = lab.llms.create(name=f"{PREFIX}llm", provider="deepseek", model_name="deepseek-chat",
                              url="https://api.deepseek.com/v1", api_key=key, temperature=0.7,
                              description="open-agentlab 示例，可删除")
        show("llms.create", llm)                                   # no api_key in it / 不含 api_key
        show("llms.update", lab.llms.update(llm["id"], temperature=0.2, max_tokens=1024))  # PATCH: only these fields / 只改这些字段
        lab.llms.update(llm["id"], clear_api_key=True)             # remove the key / 清空 Key

        emb = lab.embeddings.create(name=f"{PREFIX}embedding", provider="openai", model_name="text-embedding-3-small",
                                    url="https://api.openai.com/v1", dims=1536, api_key="sk-...", params={})
        show("embeddings.create", emb)
        show("embeddings.update", lab.embeddings.update(emb["id"], description="open-agentlab 示例"))
        show("embeddings.get", lab.embeddings.get(emb["id"]))
    finally:
        if emb:
            lab.embeddings.delete(emb["id"])
        if llm:
            lab.llms.delete(llm["id"])
        print("Temporary entries removed / 已清理临时条目")


if __name__ == "__main__":
    main()
