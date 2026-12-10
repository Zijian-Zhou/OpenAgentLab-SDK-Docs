# open-agentlab SDK documentation / open-agentlab SDK 文档

[English](#english) | [中文](#中文)

## English

This repository holds the usage documentation of **open-agentlab**, the Python SDK of AgentLab (an Internet of
Agents testbed). Each SDK version has its own complete [MkDocs](https://www.mkdocs.org/) project, written in
English and Chinese with [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) and
[mkdocs-static-i18n](https://github.com/ultrabug/mkdocs-static-i18n). GitHub Actions builds every version and
publishes the result with GitHub Pages.

Published site: <https://zijian-zhou.github.io/OpenAgentLab-SDK-Docs/>

### Layout

```text
.
├── .github/workflows/pages.yml   # builds every v*/mkdocs.yml and deploys to GitHub Pages
├── scripts/build_site.py         # builds all versions + the site root (used locally and by CI)
├── scripts/sync_examples.py      # copies a version's example scripts in and generates their pages
├── scripts/sync_templates.py     # copies a version's configuration templates in and generates their page
├── requirements.txt              # pinned MkDocs, Material and i18n versions
├── v0.0.1/                       # one folder per SDK version
│   ├── mkdocs.yml
│   ├── examples.json             # titles / descriptions / run commands of the example pages
│   ├── templates.json            # titles / calls / notes of the configuration templates
│   └── docs/                     # pages: <page>.en.md (English, default) + <page>.zh.md (Chinese)
│       ├── examples/             # Examples: index.*.md (written by hand) + generated pages, files/ (scripts, zip)
│       └── config-files/         # index.*.md (written by hand) + generated templates.*.md, files/ (JSON, zip)
└── README.md
```

### Build locally

Python 3.9 or newer:

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
mkdocs serve -f v0.0.1/mkdocs.yml  # preview one version at http://127.0.0.1:8000/
python scripts/build_site.py       # the full site, exactly as CI builds it, into site/
```

`scripts/build_site.py` builds every `v*/mkdocs.yml` with `--strict` into `site/<version>/` and writes
`site/index.html`, `site/versions.json` and `site/.nojekyll`. Use `--out <folder>` to write somewhere else. `site/`
is ignored by git. To check the result under the real base path, serve a folder that contains the output as
`OpenAgentLab-SDK-Docs/`:

```bash
mkdir -p /tmp/pages && python scripts/build_site.py --out /tmp/pages/OpenAgentLab-SDK-Docs
python -m http.server 8000 -d /tmp/pages   # open http://127.0.0.1:8000/OpenAgentLab-SDK-Docs/
```

The version selector in the header reads `versions.json` from the site root, so it only appears in the full-site
build, not under `mkdocs serve`.

### Deployment

1. One-time setup: in the repository, open **Settings → Pages** and set **Build and deployment → Source** to
   **GitHub Actions**. Nothing else is needed: the workflow brings its own permissions, and the `github-pages`
   environment that GitHub creates allows deployments from `main`.
2. Every push to `main` (or a manual run of the *Deploy documentation* workflow under **Actions**) runs
   `python scripts/build_site.py`: it builds each `v*/mkdocs.yml` with `--strict` into `site/<version>/`, writes
   `site/index.html` (a redirect to the latest version, plus a bilingual list of all versions) and
   `site/versions.json` (read by the version selector), and the workflow deploys `site/` to GitHub Pages.
   A strict-mode warning in any version fails the run, and the previous deployment stays online.
3. Each `mkdocs.yml` sets `site_url` to its published address, e.g. `https://zijian-zhou.github.io/OpenAgentLab-SDK-Docs/v0.0.1/`.

### Examples

The *Examples* section shows the SDK's example scripts: one page per script, with its source and a download link,
plus a zip of all scripts. The pages are generated: edit `<version>/examples.json` (and `examples/index.*.md`),
never the generated `examples/<script>.*.md`. When the SDK's examples change, run in the AgentLab repository (the SDK
sources sit next to this folder) and push the result:

```bash
python scripts/sync_examples.py --version v0.0.1 --source ../v0.0.1/examples
```

A script that is not listed in `examples.json` is reported; add it there (and to `nav` in `mkdocs.yml`).

### Configuration templates

*Guides · Configuration files · Templates* shows the SDK's JSON configuration templates (`<SDK version>/templates/`),
each in a JSON block with a copy button and as a download, plus a zip of all of them. The page is generated: edit
`<version>/templates.json` (and `config-files/index.*.md`), never `config-files/templates.*.md`. When the templates
change, run:

```bash
python scripts/sync_templates.py --version v0.0.1 --source ../v0.0.1/templates
```

### Add a new version

1. Copy the latest version folder: `cp -r v0.0.1 v0.0.2`.
2. In `v0.0.2/mkdocs.yml` update `site_name` (both languages) and `site_url`.
3. Run `scripts/sync_examples.py` and `scripts/sync_templates.py` for the new version (see *Examples*, *Configuration templates*). Update the pages for the changes of the new SDK version, in **both** languages (`*.en.md` and `*.zh.md`), and add
   an entry to `changelog.en.md` / `changelog.zh.md` and `compatibility.en.md` / `compatibility.zh.md`.
4. Check with `python scripts/build_site.py`, then push to `main`. No list needs editing: the script finds every
   `v*/mkdocs.yml`, sorts them by version number (`v0.0.10` after `v0.0.9`) and makes the highest one the redirect
   target and the `latest` entry of the version selector; older versions stay published unchanged.

All documentation is bilingual: every page exists as `*.en.md` and `*.zh.md` with the same structure. Use only
placeholders (such as `https://agentlab.example.com:8444`, `alk_...`, `sk-...`) and never real tokens, keys, host
names or addresses.

## 中文

本仓库存放 AgentLab（Internet of Agents 测试平台）的 Python SDK **open-agentlab** 的使用文档。每个 SDK 版本各有
一个完整的 [MkDocs](https://www.mkdocs.org/) 工程，使用 [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/)
与 [mkdocs-static-i18n](https://github.com/ultrabug/mkdocs-static-i18n) 编写中英文双语页面，由 GitHub Actions 构建
所有版本并通过 GitHub Pages 发布。

发布地址：<https://zijian-zhou.github.io/OpenAgentLab-SDK-Docs/>

### 目录结构

```text
.
├── .github/workflows/pages.yml   # 构建所有 v*/mkdocs.yml 并部署到 GitHub Pages
├── scripts/build_site.py         # 构建全部版本与站点根目录（本地与 CI 共用）
├── scripts/sync_examples.py      # 复制某版本的示例脚本并生成示例页面
├── scripts/sync_templates.py     # 复制某版本的配置模板并生成模板页面
├── requirements.txt              # 固定版本的 MkDocs、Material 与 i18n 插件
├── v0.0.1/                       # 每个 SDK 版本一个目录
│   ├── mkdocs.yml
│   ├── examples.json             # 示例页面的标题、说明与运行命令
│   ├── templates.json            # 配置模板的标题、调用方式与说明
│   └── docs/                     # 页面：<页面>.en.md（英文，默认）+ <页面>.zh.md（中文）
│       ├── examples/             # 示例：index.*.md（手写）+ 生成的页面、files/（脚本与 zip）
│       └── config-files/         # index.*.md（手写）+ 生成的 templates.*.md、files/（JSON 与 zip）
└── README.md
```

### 本地构建

需要 Python 3.9 及以上：

```bash
python -m venv .venv
source .venv/bin/activate          # Windows：.venv\Scripts\activate
pip install -r requirements.txt
mkdocs serve -f v0.0.1/mkdocs.yml  # 在 http://127.0.0.1:8000/ 预览单个版本
python scripts/build_site.py       # 与 CI 完全相同地构建整个站点到 site/
```

`scripts/build_site.py` 以 `--strict` 将每个 `v*/mkdocs.yml` 构建到 `site/<版本>/`，并生成 `site/index.html`、
`site/versions.json` 与 `site/.nojekyll`；用 `--out <目录>` 可输出到其他位置。`site/` 已被 git 忽略。若要在真实的
基础路径下检查结果，把输出放在名为 `OpenAgentLab-SDK-Docs/` 的子目录中再启动静态服务：

```bash
mkdir -p /tmp/pages && python scripts/build_site.py --out /tmp/pages/OpenAgentLab-SDK-Docs
python -m http.server 8000 -d /tmp/pages   # 打开 http://127.0.0.1:8000/OpenAgentLab-SDK-Docs/
```

页眉中的版本选择器读取站点根目录的 `versions.json`，因此只在整站构建中出现，`mkdocs serve` 下不显示。

### 部署方式

1. 一次性设置：在仓库的 **Settings → Pages** 中，将 **Build and deployment → Source** 设为 **GitHub Actions**。
   无需其他设置：工作流自带所需权限，GitHub 自动创建的 `github-pages` 环境允许从 `main` 部署。
2. 每次推送到 `main`（或在 **Actions** 中手动运行 *Deploy documentation* 工作流）时运行
   `python scripts/build_site.py`：以 `--strict` 将每个 `v*/mkdocs.yml` 构建到 `site/<版本>/`，生成
   `site/index.html`（跳转到最新版本，并以中英双语列出全部版本）与 `site/versions.json`（供版本选择器读取），
   然后由工作流把 `site/` 部署到 GitHub Pages。任一版本在严格模式下出现警告都会使本次运行失败，线上保留上一次的部署。
3. 各 `mkdocs.yml` 的 `site_url` 为该版本的发布地址，例如 `https://zijian-zhou.github.io/OpenAgentLab-SDK-Docs/v0.0.1/`。

### 示例

“示例”部分展示 SDK 的示例脚本：每个脚本一页，含源代码与下载链接，另有全部脚本的 zip。这些页面是生成的：请修改
`<版本>/examples.json`（以及 `examples/index.*.md`），不要直接改生成的 `examples/<脚本>.*.md`。SDK 的示例有变化时，
在 AgentLab 仓库中（SDK 源码就在本目录旁）运行下面的命令，再推送结果：

```bash
python scripts/sync_examples.py --version v0.0.1 --source ../v0.0.1/examples
```

未在 `examples.json` 中列出的脚本会被提示；请把它补进去（并加入 `mkdocs.yml` 的 `nav`）。

### 配置模板

“使用指南 · 配置文件 · 配置模板”页面展示 SDK 的 JSON 配置模板（`<SDK 版本>/templates/`）：每个模板以带复制按钮的 JSON
代码块展示并可下载，另有全部模板的 zip。该页面是生成的：请修改 `<版本>/templates.json`（以及 `config-files/index.*.md`），
不要直接改 `config-files/templates.*.md`。模板有变化时运行：

```bash
python scripts/sync_templates.py --version v0.0.1 --source ../v0.0.1/templates
```

### 新增版本

1. 复制最新的版本目录：`cp -r v0.0.1 v0.0.2`。
2. 修改 `v0.0.2/mkdocs.yml` 中的 `site_name`（两种语言）与 `site_url`。
3. 为新版本运行 `scripts/sync_examples.py` 与 `scripts/sync_templates.py`（见“示例”“配置模板”），并按新版本 SDK 的变化更新页面，**两种语言**（`*.en.md` 与 `*.zh.md`）同步修改，并在 `changelog.en.md` /
   `changelog.zh.md`、`compatibility.en.md` / `compatibility.zh.md` 中补充条目。
4. 用 `python scripts/build_site.py` 检查后推送到 `main`。无需修改任何列表：脚本自动发现所有 `v*/mkdocs.yml`，
   按版本号排序（`v0.0.10` 排在 `v0.0.9` 之后），以最高版本作为跳转目标和版本选择器中的 `latest`；
   旧版本保持原样继续发布。

全部文档均为双语：每个页面同时有结构相同的 `*.en.md` 与 `*.zh.md`。示例中只使用占位值（如
`https://agentlab.example.com:8444`、`alk_...`、`sk-...`），不得出现真实的 Token、Key、主机名或地址。
