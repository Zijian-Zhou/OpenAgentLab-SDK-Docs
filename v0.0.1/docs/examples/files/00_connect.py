"""00 Connect: Client, info / me, HTTPS certificate verification, exception types, low-level get / paginate.
00 连接平台：Client、info / me、HTTPS 证书校验、错误类型、底层 get / paginate。

Shows / 演示：
  * agentlab.Client() connects from AGENTLAB_URL / AGENTLAB_TOKEN / AGENTLAB_CA_BUNDLE;
    the explicit form is agentlab.Client(url, token=..., verify="agentlab-registry-ca.pem")
    agentlab.Client() 从上述环境变量连接；等价的显式写法如上
  * secure_url rules: https when no scheme; plain http to another machine refused (unless allow_insecure=True)
    secure_url 规则：不写协议默认 https；明文 http 发往非本机地址被拒（除非 allow_insecure=True）
  * lab.info(), lab.me(), lab.get(...), lab.paginate(...)
  * exceptions / 错误类型：NotFound, PermissionDenied, AuthenticationError, ValidationError, Conflict, AgentLabError
Scopes: any valid token (info / me); listing Agents needs agents:read.
需要的 scope：任意有效 Token 即可（info / me）；列 Agent 需要 agents:read。
Does not change the platform. / 不改变平台状态。
"""

import os

from _common import agentlab, connect, parser, show


def main():
    parser(__doc__).parse_args()

    # 1) plain http to another machine: refused before any request (offline)
    #    明文 http 发往其他机器：SDK 在发请求之前就拒绝（不联网）
    try:
        agentlab.Client("http://registry.example:8000", token="alk_placeholder", check=False)
    except agentlab.AgentLabError as exc:
        print("Plain HTTP refused / 明文 HTTP 被拒:", exc)
    offline = agentlab.Client("registry.example:8444", token="alk_placeholder", check=False)
    print("No scheme means https / 不写协议默认 https:", offline.url)

    # 2) connect for real (check=True calls info() and checks the SDK API version)
    #    真正连接（check=True 时构造即调用 info()，并检查 SDK API 版本）
    lab = connect()
    print(lab, "| CA bundle:", "AGENTLAB_CA_BUNDLE" if os.environ.get("AGENTLAB_CA_BUNDLE") else "system CAs / 系统 CA")
    show("info()", lab.info())
    me = lab.me()
    show("me()", me)

    # 3) low-level calls: paths relative to /api/sdk/v1/ / 底层调用：路径相对 /api/sdk/v1/
    show("get('me')", lab.get("me"))
    first = []
    for agent in lab.paginate("agents", page_size=50):
        first.append(agent.get("name"))
        if len(first) >= 5:
            break
    print("paginate('agents') first 5 / 前 5 个:", first)

    # 4) exception types / 错误类型
    try:
        lab.llms.get("sdk-example-does-not-exist")
    except agentlab.NotFound as exc:
        print("NotFound:", exc, "| status", exc.status, "| code", exc.code)
    except agentlab.PermissionDenied as exc:  # the token lacks llms:read / Token 没有 llms:read
        print("PermissionDenied:", exc)
    try:
        agentlab.Client(lab.url, token="alk_invalid-token-for-the-example")
    except agentlab.AuthenticationError as exc:
        print("AuthenticationError:", exc)
    except agentlab.AgentLabError as exc:  # other errors / 其他错误
        print("AgentLabError:", exc)
    print("Every error derives from AgentLabError / 全部错误都继承 AgentLabError:",
          [cls.__name__ for cls in (agentlab.AuthenticationError, agentlab.PermissionDenied, agentlab.NotFound,
                                    agentlab.Conflict, agentlab.ValidationError, agentlab.IncompatiblePlatform)])


if __name__ == "__main__":
    main()
