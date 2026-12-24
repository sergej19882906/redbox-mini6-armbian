#!/usr/bin/env python3
"""Автогенерация docs/hw-matrix.md из issue с label hw-confirmed.

Запуск: GH_TOKEN=... python3 scripts/hw-matrix.py [--repo owner/repo] [--output docs/hw-matrix.md]
Требует gh CLI. Issue берутся через `gh issue list --label hw-confirmed`;
образ извлекается из ответа формы hardware-test (поле "Образ и версия").
"""
import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone


def gh_issues(repo: str) -> list[dict]:
    out = subprocess.run(
        ["gh", "issue", "list", "--repo", repo, "--state", "all",
         "--label", "hw-confirmed", "--limit", "200",
         "--json", "number,title,url,body,closedAt,createdAt"],
        capture_output=True, text=True, check=True,
    ).stdout
    return json.loads(out)


def form_answer(body: str, label: str) -> str:
    # GitHub сохраняет ответы issue-form как "### <label>\n\n<ответ>"
    m = re.search(rf"^### {re.escape(label)}\s*\n+([^\n#]+)", body or "", re.M)
    return m.group(1).strip() if m else "—"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="sergej19882906/redbox-mini6-armbian")
    ap.add_argument("--output", default="docs/hw-matrix.md")
    args = ap.parse_args()

    issues = gh_issues(args.repo)
    rows = []
    for it in issues:
        image = form_answer(it.get("body", ""), "Образ и версия")
        date = (it.get("closedAt") or it.get("createdAt") or "")[:10]
        rows.append((image, it["number"], it["title"], it["url"], date))
    rows.sort(key=lambda r: (r[0], r[4]))

    counts = Counter(r[0] for r in rows)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Матрица HW-тестов (автогенерация)",
        "",
        f"Обновлено: {now}. Источник: issue с label `hw-confirmed`",
        "(заполненная форма «Тест на железе», закрытая как completed).",
        "",
        "## Сводка по образам",
        "",
        "| Образ | Подтверждённых тестов |",
        "|---|---|",
    ]
    for image, n in sorted(counts.items()):
        lines.append(f"| {image} | {n} |")
    lines += [
        "",
        "## Все подтверждённые тесты",
        "",
        "| Образ | Issue | Заголовок | Дата |",
        "|---|---|---|---|",
    ]
    for image, num, title, url, date in rows:
        lines.append(f"| {image} | [#{num}]({url}) | {title} | {date} |")
    lines.append("")

    with open(args.output, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"wrote {args.output}: {len(rows)} confirmed test(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
