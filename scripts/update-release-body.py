#!/usr/bin/env python3
"""Update the GitHub release body with the Lakka asset row + checksum.

Idempotent: if the body already mentions this asset, the row/checksum are
replaced; otherwise they are appended.

Usage: update-release-body.py <tag> <asset-name> <sha256>
Env: GH_TOKEN (or GITHUB_TOKEN), GITHUB_REPOSITORY.
"""
import json
import os
import re
import sys
import urllib.request


def api(url, token, data=None, method=None):
    req = urllib.request.Request(url, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    body = None
    if data is not None:
        body = json.dumps(data).encode()
        req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, body) as r:
        return json.loads(r.read().decode()) if r.status != 204 else None


def human_size(nbytes):
    mb = nbytes / (1024 * 1024)
    return f"{mb:.0f} МБ" if mb >= 1 else f"{nbytes/1024:.0f} КБ"


def main():
    tag, asset, sha = sys.argv[1], sys.argv[2], sys.argv[3]
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    repo = os.environ["GITHUB_REPOSITORY"]
    rel = api(f"https://api.github.com/repos/{repo}/releases/tags/{tag}", token)
    body = rel["body"] or ""
    date_m = re.search(r"(\d{8})", asset)
    date = date_m.group(1) if date_m else ""
    size_mb = human_size(rel_asset_size(rel, asset))

    desc = (
        "**Lakka 6.1** (RetroArch 1.22.2, ядро 6.18.7) — официальный образ Tanix TX6 "
        "+ DTB Redbox Mini 6 (1 ГБ RAM, Ethernet AC200, ИК) + **Wi-Fi XR819** "
        "(драйвер собран под ядро Lakka и встроен в SYSTEM)"
    )
    row = f"| `{asset}` | {size_mb} | {desc} |"
    checksum = f"{sha}  {asset}"

    # --- honest wording: our stock LE build has no xradio driver (Wi-Fi does not work)
    body = body.replace(
        "| `libreelec-redbox-mini6-20261207.img.xz` | 168 МБ | LibreELEC 12.95 (Kodi, устройство tanix-tx6) + **Wi-Fi XR819** |",
        "| `libreelec-redbox-mini6-20261207.img.xz` | 168 МБ | LibreELEC 12.95 (Kodi, устройство tanix-tx6). Ethernet/CEC/ИК/USB — да; **Wi-Fi XR819 не работает** (в LE нет драйвера xradio) — LAN или USB-донгл |",
    )

    # --- bullet in "Что нового" (insert before the "## Состав релиза" heading)
    bullet = f"- **Lakka 6.1 (RetroArch)** добавлен в релиз: RetroArch 1.22.2 на ядре 6.18.7, DTB Redbox Mini 6 (1 ГБ RAM), Ethernet/ИК/CEC + **Wi-Fi XR819** (модуль собран под ядро Lakka и встроен в SYSTEM)."
    if "## Состав релиза" in body and bullet not in body:
        body = body.replace("## Состав релиза", bullet + "\n\n## Состав релиза", 1)

    # --- table row: replace any old lakka row, else append after last row of the table
    body = re.sub(r"^\| `redbox-mini6-lakka-[^\n]*\|\n", "", body, flags=re.M)
    lines = body.split("\n")
    last_row = max(i for i, l in enumerate(lines) if l.startswith("| `"))
    lines.insert(last_row + 1, row)
    body = "\n".join(lines)

    # --- checksums code block: replace or add the lakka line
    body = re.sub(rf"^[0-9a-f]{{64}}  {re.escape(asset)}\n", "", body, flags=re.M)
    body = re.sub(r"^[0-9a-f]{64}  redbox-mini6-lakka-\d{8}\.img\.gz\n", "", body, flags=re.M)
    m = re.search(r"(```\n(?:[0-9a-f]{64}  .+\n)+)`{3}", body)
    if m:
        body = body.replace(m.group(1), m.group(1) + checksum + "\n")
    else:
        body += f"\n```\n{checksum}\n```\n"

    api(
        f"https://api.github.com/repos/{repo}/releases/{rel['id']}",
        token,
        data={"body": body},
        method="PATCH",
    )
    print("release body updated")


def rel_asset_size(rel, name):
    for a in rel.get("assets", []):
        if a["name"] == name:
            return a["size"]
    return 0


if __name__ == "__main__":
    main()
