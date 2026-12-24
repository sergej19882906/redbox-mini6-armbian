#!/usr/bin/env python3
"""Генерация docs/index.html — страницы загрузок (GitHub Pages, /docs).

Запуск: GH_TOKEN=... python3 scripts/update-pages.py [--repo owner/repo] [--output docs/index.html]
Требует gh CLI. Берётся последний опубликованный релиз, в таблицу попадают
все его ресурсы + sha256 из checksums/ (если имя совпало).
"""
import argparse
import html
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def gh_json(args: list[str]) -> dict:
    out = subprocess.run(["gh"] + args, capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="sergej19882906/redbox-mini6-armbian")
    ap.add_argument("--output", default="docs/index.html")
    args = ap.parse_args()

    latest = gh_json(["release", "list", "--repo", args.repo, "--limit", "1",
                      "--json", "tagName"])[0]["tagName"]
    rel = gh_json(["release", "view", latest, "--repo", args.repo,
                   "--json", "tagName,name,publishedAt,assets,url"])
    rel["htmlUrl"] = rel.get("url", "")

    checksums = {}
    cdir = Path(__file__).resolve().parent.parent / "checksums"
    if cdir.is_dir():
        for f in cdir.glob("*.sha256"):
            first = f.read_text(encoding="utf-8").splitlines()[0] if f.read_text(encoding="utf-8").splitlines() else ""
            checksums[f.name[:-len(".sha256")]] = first.split()[0] if first else ""

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    rows = []
    for a in sorted(rel["assets"], key=lambda x: x["name"]):
        name = a["name"]
        dl = f"https://github.com/{args.repo}/releases/download/{rel['tagName']}/{name}"
        sha = checksums.get(name, "")
        sha_cell = f"<code>{html.escape(sha[:16])}…</code>" if sha else "—"
        rows.append(
            "<tr>"
            f'<td><a href="{html.escape(dl)}">{html.escape(name)}</a></td>'
            f"<td>{a['size'] / 1e6:.0f} MB</td>"
            f"<td>{sha_cell}</td>"
            "</tr>"
        )

    doc = f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Redbox Mini 6 (v1) — образы и прошивки</title>
<style>
 body {{ font-family: system-ui, sans-serif; max-width: 960px; margin: 2em auto; padding: 0 1em; line-height: 1.5; }}
 table {{ border-collapse: collapse; width: 100%; }}
 td, th {{ border-bottom: 1px solid #ddd; padding: .4em .6em; text-align: left; }}
 code {{ background: #f4f4f4; padding: 0 .3em; }}
</style>
</head>
<body>
<h1>Redbox Mini 6 (v1) — образы и прошивки</h1>
<p>Последний релиз: <a href="{html.escape(rel['htmlUrl'])}"><strong>{html.escape(rel['tagName'])}</strong></a>
({(rel.get('publishedAt') or '')[:10]}). Все релизы — на <a href="https://github.com/{html.escape(args.repo)}/releases">странице релизов</a>,
зеркало — <a href="https://yadi.sk/d/QIc2IikOeLIFSQ">Яндекс.Диск</a>.
🇬🇧 <a href="https://github.com/{html.escape(args.repo)}/blob/main/README.en.md">English README</a></p>
<table>
<tr><th>Файл</th><th>Размер</th><th>sha256</th></tr>
{''.join(rows)}
</table>
<p>Перед прошивкой проверяйте контрольную сумму: <code>bash scripts/verify-release.sh &lt;файл&gt;</code>
(скрипт в <a href="https://github.com/{html.escape(args.repo)}">репозитории</a>).
Есть результат теста на железе? Откройте issue по шаблону «Тест на железе» —
см. <a href="https://github.com/{html.escape(args.repo)}/blob/main/docs/hw-matrix.md">матрицу HW-тестов</a>.</p>
<p><small>Страница автогенерируется (`.github/workflows/pages.yml`), {now} UTC.</small></p>
</body>
</html>
"""
    Path(args.output).write_text(doc, encoding="utf-8")
    print(f"wrote {args.output}: release {rel['tagName']}, {len(rel['assets'])} asset(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
