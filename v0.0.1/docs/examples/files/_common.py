"""Shared helpers of the examples: connect from environment variables, the --apply switch, printing.
示例共用的小工具：从环境变量连接平台、--apply 开关、打印结果。

Environment variables (read by agentlab.Client) / 环境变量（由 agentlab.Client 读取）：
    AGENTLAB_URL        the platform's SDK gateway, e.g. https://agentlab.example.com:8444
                        平台 SDK 网关，例如 https://agentlab.example.com:8444
    AGENTLAB_TOKEN      API token (alk_...), read from the environment only, never hard-coded
                        API Token（alk_...），只从环境变量读，示例里从不写死
    AGENTLAB_CA_BUNDLE  Registry CA (PEM), to verify the gateway's certificate
                        Registry CA（PEM），用于校验网关证书
Examples only / 仅示例使用：
    AGENTLAB_ALLOW_INSECURE=1  allow plain http to another machine (not recommended; the SDK warns)
                               允许经明文 http 访问非本机地址（不推荐，SDK 会警告）
"""

import argparse
import json
import os
import sys

try:
    import agentlab
except ImportError:  # not installed with pip install -e .: use the repository's src/ / 未安装时直接用仓库里的 src/
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
    import agentlab

PREFIX = "sdk-example-"   # prefix of every temporary resource / 示例新建的临时资源都以此为前缀


def parser(doc):
    """Argument parser with --apply; without --apply only read-only steps run.
    带 --apply 的命令行解析器；不加 --apply 时只做只读操作。"""
    ap = argparse.ArgumentParser(description=(doc or "").strip().splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true",
                    help="run the steps that change the platform (temporary sdk-example- resources are cleaned up) / "
                         "执行会改变平台状态的步骤（新建后清理 sdk-example- 临时资源）")
    return ap


def connect():
    """agentlab.Client(): URL / token / CA from the environment.
    agentlab.Client()：URL / Token / CA 从环境变量读取。"""
    return agentlab.Client(allow_insecure=os.environ.get("AGENTLAB_ALLOW_INSECURE") == "1")


def show(title, value, limit=1200):
    text = json.dumps(value, ensure_ascii=False, indent=2, default=str)
    if len(text) > limit:
        text = text[:limit] + "\n  ...(truncated / 截断)"
    print(f"== {title}\n{text}")


def skipped(what):
    print(f"-- [read-only / 只读模式] skipped / 跳过: {what} (add --apply to run / 加 --apply 执行)")


def names(records, key="name"):
    return [record.get(key) for record in records]
