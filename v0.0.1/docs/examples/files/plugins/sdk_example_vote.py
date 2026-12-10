"""Example controller plugin (runs on the Agent, not here): round 1 picks at most max_agents Agents; majority vote.
示例控制器插件（在 Agent 上运行，不在本机运行）：第 1 轮最多选 max_agents 个 Agent，答案多数投票。

Written against the platform's base class (from Controllers import Controller); mounted by 08_plugins_register.py.
它按平台的基类编写（from Controllers import Controller），由 08_plugins_register.py 挂载到平台。
The Controllers module is not needed locally; py_compile only checks the syntax.
本机无需安装 Controllers 模块；py_compile 只检查语法。
"""

from Controllers import Controller


class SdkExampleVote(Controller):
    def select_agents(self, view):
        limit = min(int(self.params.get("max_agents", 3)), view["max_subtasks"])
        chosen = [item["name"] for item in view["candidates"]][:limit]
        return {"agents": chosen, "reason": f"first {len(chosen)} candidates"}
