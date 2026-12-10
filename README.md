# open-agentlab SDK documentation / open-agentlab SDK 文档

[English](#english) | [中文](#中文)

## English

This repository holds the usage documentation of **open-agentlab**, the Python SDK of AgentLab (an Internet of
Agents testbed). Each SDK version has its own complete [MkDocs](https://www.mkdocs.org/) project, written in
English and Chinese with [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) and
[mkdocs-static-i18n](https://github.com/ultrabug/mkdocs-static-i18n). GitHub Actions builds every version and
publishes the result with GitHub Pages.

Published site (placeholder, fill in after the first deployment): `https://<owner>.github.io/<docs-repo>/`

### Layout

```text
.
├── .github/workflows/pages.yml   # builds every v*/mkdocs.yml and deploys to GitHub Pages
├── requirements.txt              # pinned MkDocs, Material and i18n versions
├── v0.0.1/                       # one folder per SDK version
│   ├── mkdocs.yml
│   └── docs/                     # pages: <page>.en.md (English, default) + <page>.zh.md (Chinese)
└── README.md
```

### Build locally

Python 3.9 or newer:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
mkdocs serve -f v0.0.1/mkdocs.yml  # preview at http://127.0.0.1:8000/
mkdocs build --strict -f v0.0.1/mkdocs.yml -d ../site/v0.0.1   # a static build, as CI does it
```

`-d` is resolved relative to the `mkdocs.yml` folder, so `../site/v0.0.1` puts the output in `site/v0.0.1` at the
repository root (ignored by git).

### Deployment

1. In the repository settings, open **Pages** and set **Source** to **GitHub Actions**.
2. Every push to `main` (or a manual run of the *Deploy documentation* workflow) builds each `v*/mkdocs.yml`
   with `--strict` into `site/<version>/`, writes `site/index.html` (a redirect to the latest version, plus a list
   of all versions) and `site/versions.json` (read by the version selector), and deploys `site/` to GitHub Pages.
3. After the first deployment, replace the placeholder `site_url` comment in each `mkdocs.yml` with the real
   address, e.g. `https://<owner>.github.io/<docs-repo>/v0.0.1/`.

### Add a new version

1. Copy the latest version folder: `cp -r v0.0.1 v0.0.2`.
2. In `v0.0.2/mkdocs.yml` update `site_name` (both languages) and `site_url`.
3. Update the pages for the changes of the new SDK version, in **both** languages (`*.en.md` and `*.zh.md`), and add
   an entry to `changelog.en.md` / `changelog.zh.md` and `compatibility.en.md` / `compatibility.zh.md`.
4. Check with `mkdocs build --strict -f v0.0.2/mkdocs.yml`, then push to `main`. The workflow picks the highest
   version as the latest one; older versions stay published unchanged.

All documentation is bilingual: every page exists as `*.en.md` and `*.zh.md` with the same structure. Use only
placeholders (such as `https://agentlab.example.com:8444`, `alk_...`, `sk-...`) and never real tokens, keys, host
names or addresses.

## 中文

本仓库存放 AgentLab（Internet of Agents 测试平台）的 Python SDK **open-agentlab** 的使用文档。每个 SDK 版本各有
一个完整的 [MkDocs](https://www.mkdocs.org/) 工程，使用 [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/)
与 [mkdocs-static-i18n](https://github.com/ultrabug/mkdocs-static-i18n) 编写中英文双语页面，由 GitHub Actions 构建
所有版本并通过 GitHub Pages 发布。

发布地址（占位，首次部署后填写）：`https://<owner>.github.io/<docs-repo>/`

### 目录结构

```text
.
├── .github/workflows/pages.yml   # 构建所有 v*/mkdocs.yml 并部署到 GitHub Pages
├── requirements.txt              # 固定版本的 MkDocs、Material 与 i18n 插件
├── v0.0.1/                       # 每个 SDK 版本一个目录
│   ├── mkdocs.yml
│   └── docs/                     # 页面：<页面>.en.md（英文，默认）+ <页面>.zh.md（中文）
└── README.md
```

### 本地构建

需要 Python 3.9 及以上：

```bash
python -m venv .venv
source .venv/bin/activate          # Windows：.venv\Scripts\activate
pip install -r requirements.txt
mkdocs serve -f v0.0.1/mkdocs.yml  # 在 http://127.0.0.1:8000/ 预览
mkdocs build --strict -f v0.0.1/mkdocs.yml -d ../site/v0.0.1   # 与 CI 相同的静态构建
```

`-d` 以 `mkdocs.yml` 所在目录为基准，因此 `../site/v0.0.1` 会输出到仓库根目录的 `site/v0.0.1`（已被 git 忽略）。

### 部署方式

1. 在仓库设置的 **Pages** 中，将 **Source** 设为 **GitHub Actions**。
2. 每次推送到 `main`（或手动运行 *Deploy documentation* 工作流）时，工作流以 `--strict` 将每个 `v*/mkdocs.yml`
   构建到 `site/<版本>/`，生成 `site/index.html`（跳转到最新版本，并列出全部版本）与 `site/versions.json`
   （供版本选择器读取），然后把 `site/` 部署到 GitHub Pages。
3. 首次部署后，将各 `mkdocs.yml` 中 `site_url` 的占位注释改为实际地址，例如
   `https://<owner>.github.io/<docs-repo>/v0.0.1/`。

### 新增版本

1. 复制最新的版本目录：`cp -r v0.0.1 v0.0.2`。
2. 修改 `v0.0.2/mkdocs.yml` 中的 `site_name`（两种语言）与 `site_url`。
3. 按新版本 SDK 的变化更新页面，**两种语言**（`*.en.md` 与 `*.zh.md`）同步修改，并在 `changelog.en.md` /
   `changelog.zh.md`、`compatibility.en.md` / `compatibility.zh.md` 中补充条目。
4. 用 `mkdocs build --strict -f v0.0.2/mkdocs.yml` 检查后推送到 `main`。工作流以版本号最高者为最新版本，
   旧版本保持原样继续发布。

全部文档均为双语：每个页面同时有结构相同的 `*.en.md` 与 `*.zh.md`。示例中只使用占位值（如
`https://agentlab.example.com:8444`、`alk_...`、`sk-...`），不得出现真实的 Token、Key、主机名或地址。
