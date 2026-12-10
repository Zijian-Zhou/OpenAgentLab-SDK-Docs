#!/usr/bin/env python3
"""Build every documentation version into one GitHub Pages site.

Finds every ``v*/mkdocs.yml`` at the repository root, builds each one with ``mkdocs build --strict`` into
``<out>/<version>/`` and writes the site root:

* ``index.html``    - redirects to the newest version and lists all versions (English + Chinese);
* ``versions.json`` - mike-compatible version list, read by the Material version selector
                      (``extra.version.provider: mike`` in each ``mkdocs.yml``);
* ``.nojekyll``     - serve the files as they are.

Used the same way locally and by ``.github/workflows/pages.yml``::

    python scripts/build_site.py                  # output in ./site
    python scripts/build_site.py --out /tmp/site  # output elsewhere

将所有 ``v*/mkdocs.yml`` 以 ``mkdocs build --strict`` 构建到 ``<out>/<版本>/``，并在站点根目录生成
``index.html``（跳转到最新版本并列出全部版本，中英双语）、``versions.json``（供 Material 版本选择器读取）
与 ``.nojekyll``。本地与 CI（``.github/workflows/pages.yml``）使用同一命令。
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION_DIR = re.compile(r"^v\d+(\.\d+)*([.\-][0-9A-Za-z.\-]+)?$")


def version_key(name: str) -> tuple:
    """Sort key: numeric parts compare as numbers, so v0.0.10 > v0.0.9; a pre-release sorts below its release."""
    core, _, suffix = name.lstrip("v").partition("-")
    numbers = tuple(int(p) if p.isdigit() else 0 for p in core.split("."))
    return numbers, (0, suffix) if suffix else (1, "")


def find_versions() -> list[str]:
    """Version folders that hold a mkdocs.yml, newest first."""
    names = [p.parent.name for p in ROOT.glob("v*/mkdocs.yml") if VERSION_DIR.match(p.parent.name)]
    return sorted(names, key=version_key, reverse=True)


def build_version(version: str, out: Path) -> None:
    config = ROOT / version / "mkdocs.yml"
    target = out / version
    print(f"==> Building {version} -> {target}", flush=True)
    subprocess.run(
        [sys.executable, "-m", "mkdocs", "build", "--strict", "--clean", "-f", str(config), "-d", str(target)],
        check=True,
        cwd=ROOT,
    )


def write_root(versions: list[str], out: Path) -> None:
    latest = versions[0]
    entries = [{"version": v, "title": v, "aliases": ["latest"] if v == latest else []} for v in versions]
    (out / "versions.json").write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")

    def item(v: str) -> str:
        tag = ' <span class="tag">latest / 最新</span>' if v == latest else ""
        e = html.escape(v)
        return (f'      <li><a href="./{e}/">{e}</a>{tag}'
                f' &middot; <a href="./{e}/zh/">中文</a></li>')

    items = "\n".join(item(v) for v in versions)
    latest_e = html.escape(latest)
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>open-agentlab SDK documentation / 文档</title>
  <meta http-equiv="refresh" content="0; url=./{latest_e}/">
  <link rel="canonical" href="./{latest_e}/">
  <style>
    body {{ font-family: system-ui, -apple-system, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
           max-width: 40rem; margin: 3rem auto; padding: 0 1rem; line-height: 1.6; color: #222; }}
    a {{ color: #3f51b5; }}
    .tag {{ font-size: .8em; background: #e8eaf6; border-radius: .3em; padding: 0 .4em; }}
  </style>
</head>
<body>
  <h1>open-agentlab SDK documentation</h1>
  <p>Redirecting to the latest version, <a href="./{latest_e}/">{latest_e}</a>.<br>
     正在跳转到最新版本 <a href="./{latest_e}/">{latest_e}</a>。</p>
  <h2>All versions / 所有版本</h2>
  <ul>
{items}
  </ul>
</body>
</html>
"""
    (out / "index.html").write_text(page, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build all documentation versions into one site.")
    parser.add_argument("--out", default=str(ROOT / "site"), help="output folder (default: ./site)")
    args = parser.parse_args()
    out = Path(args.out).resolve()
    if out == ROOT or out in ROOT.parents or any(out.glob("*/mkdocs.yml")) or (out / "mkdocs.yml").exists():
        print(f"Refusing to use {out} as output: it would delete the sources", file=sys.stderr)
        return 1

    versions = find_versions()
    if not versions:
        print("No v*/mkdocs.yml found", file=sys.stderr)
        return 1

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for version in versions:
        build_version(version, out)
    write_root(versions, out)
    print(f"==> Site written to {out}; versions: {', '.join(versions)}; latest: {versions[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
