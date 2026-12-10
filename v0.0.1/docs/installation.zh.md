# 安装

## 环境要求

- Python 3.9 及以上。
- AgentLab 平台 0.3.13 及以上（SDK API v1），并能访问其 SDK 网关。
- 一个 AgentLab API Token（`alk_...`），参见[认证与权限](authentication.md)。
- 可选：pandas 1.5 及以上，用于以 DataFrame 形式获取结果（`analysis` 附加依赖）。

## 从源码安装

在 SDK 目录（SDK 仓库中包含 `pyproject.toml` 的 `v0.0.1/` 目录）下执行：

```bash
pip install -e .              # 只依赖标准库
pip install -e ".[analysis]"  # 额外安装 pandas，用于 as_dataframe=True
```

发行包名为 `open-agentlab`，导入的包名为 `agentlab`：

```python
import agentlab
print(agentlab.__version__)   # 0.0.1
```

!!! info "软件包索引"
    0.0.1 版本从源码安装。附加依赖名为 `analysis`：当软件包可从索引获取后，可使用
    `pip install "open-agentlab[analysis]"`。

## 获取 Registry CA

平台通过 HTTPS 提供 SDK API，证书由平台自己的 Registry CA 签发。请先下载一次 CA 文件（PEM），并让 SDK 使用它：

- 在平台页面「Registry 管理 · API Token · 下载 Registry CA」下载；或
- 请平台管理员在服务端执行 `manage.py sdk_gateway --print-ca` 导出。

请将页面上显示的 CA 指纹与管理员提供的指纹核对一致。之后继续阅读[快速开始](quickstart.md)。

## 验证安装

单元测试基于模拟传输层运行，不访问任何服务器：

```bash
python -m unittest discover -s tests
```
