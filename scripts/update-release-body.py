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

    # --- LibreELEC row: refresh to the current LE asset (XR819 Wi-Fi baked in)
    le_assets = [a for a in rel.get("assets", []) if re.match(r"libreelec-redbox-mini6-\d{8}\.img\.xz$", a["name"])]
    if le_assets:
        le_asset = le_assets[0]["name"]
        le_row = (
            f"| `{le_asset}` | {human_size(le_assets[0]['size'])} "
            "| LibreELEC 12.95 (Kodi, устройство tanix-tx6) + **Wi-Fi XR819 встроен** "
            "(драйвер xradio собран под ядро LE 7.3.4 и добавлен в SYSTEM). Ethernet/CEC/ИК/USB — да |"
        )
        body = re.sub(r"^\| `libreelec-redbox-mini6-[^|\n]*\|.*\|\n", "", body, flags=re.M)
        lines = body.split("\n")
        idx = next(i for i, l in enumerate(lines) if l.startswith("| `redbox-mini6-lxqt-"))
        lines.insert(idx + 1, le_row)
        body = "\n".join(lines)

        le_bullet = (
            "- **Wi-Fi XR819 теперь работает и в LibreELEC**: драйвер xradio собран под ядро LE 7.3.4 "
            f"и встроен в SYSTEM (образ `{le_asset}`)."
        )
        if "## Состав релиза" in body and le_bullet not in body:
            body = body.replace("## Состав релиза", le_bullet + "\n\n## Состав релиза", 1)

        sidecar = release_asset_text(rel, "libreelec-redbox-mini6.sha256", token)
        if sidecar:
            le_sha = sidecar.split()[0]
            body = re.sub(r"^[0-9a-f]{64}  libreelec-redbox-mini6-\d{8}\.img\.xz\n", "", body, flags=re.M)
            m = re.search(r"(```\n(?:[0-9a-f]{64}  .+\n)+)`{3}", body)
            if m:
                body = body.replace(m.group(1), m.group(1) + f"{le_sha}  {le_asset}\n")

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

    # --- Velvet OS row: refresh to the current velvet asset (placed after Lakka)
    vl_assets = [a for a in rel.get("assets", []) if re.match(r"redbox-mini6-velvet-\d{8}\.img\.gz$", a["name"])]
    if vl_assets:
        vl_asset = vl_assets[0]["name"]
        vl_row = (
            f"| `{vl_asset}` | {human_size(vl_assets[0]['size'])} "
            "| Velvet OS (Debian 13 trixie, XFCE, \u044f\u0434\u0440\u043e 6.18.34) \u2014 u-boot Tanix TX6 "
            "+ DTB Redbox Mini 6 (mem=1024M) + **Wi-Fi XR819** (\u043c\u043e\u0434\u0443\u043b\u044c \u0441\u043e\u0431\u0440\u0430\u043d \u043f\u043e\u0434 \u044f\u0434\u0440\u043e \u043e\u0431\u0440\u0430\u0437\u0430 "
            "\u0438 \u0434\u043e\u0431\u0430\u0432\u043b\u0435\u043d \u0432 rootfs) + **cedrus + mpv (hwdec=v4l2request)**. "
            "Ethernet/\u0418\u041a/USB \u2014 \u0434\u0430 |"
        )
        body = re.sub(r"^\| `redbox-mini6-velvet-[^\|\n]*\|.*\|\n", "", body, flags=re.M)
        lines = body.split("\n")
        last_row = max(i for i, l in enumerate(lines) if l.startswith("| `"))
        lines.insert(last_row + 1, vl_row)
        body = "\n".join(lines)

        vl_bullet = (
            "- **Velvet OS (Debian 13 trixie)** \u0434\u043e\u0431\u0430\u0432\u043b\u0435\u043d \u0432 \u0440\u0435\u043b\u0438\u0437: XFCE \u043d\u0430 \u044f\u0434\u0440\u0435 6.18.34, "
            "u-boot Tanix TX6, DTB Redbox Mini 6 (mem=1024M), **Wi-Fi XR819** \u0432\u0441\u0442\u0440\u043e\u0435\u043d "
            "(\u043c\u043e\u0434\u0443\u043b\u044c \u0441\u043e\u0431\u0440\u0430\u043d \u043f\u043e\u0434 \u044f\u0434\u0440\u043e \u043e\u0431\u0440\u0430\u0437\u0430), "
            "**\u0432\u0438\u0434\u0435\u043e\u0434\u0435\u043a\u043e\u0434\u0435\u0440 cedrus + mpv \u0441 \u0430\u043f\u043f\u0430\u0440\u0430\u0442\u043d\u044b\u043c \u0434\u0435\u043a\u043e\u0434\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u0435\u043c** (hwdec=v4l2request)."
        )
        if re.search(r"^- \*\*Velvet OS \(Debian 13 trixie\)\*\*[\s\S]*?(?=\n- |\n\n|\n## )", body, re.M):
            body = re.sub(r"^- \*\*Velvet OS \(Debian 13 trixie\)\*\*[^\n]*\n", vl_bullet + "\n", body, flags=re.M)
        elif "## \u0421\u043e\u0441\u0442\u0430\u0432 \u0440\u0435\u043b\u0438\u0437\u0430" in body:
            body = body.replace("## \u0421\u043e\u0441\u0442\u0430\u0432 \u0440\u0435\u043b\u0438\u0437\u0430", vl_bullet + "\n\n## \u0421\u043e\u0441\u0442\u0430\u0432 \u0440\u0435\u043b\u0438\u0437\u0430", 1)

        vl_sidecar = release_asset_text(rel, vl_asset + ".sha256", token)
        if vl_sidecar:
            vl_sha = vl_sidecar.split()[0]
            body = re.sub(r"^[0-9a-f]{64}  redbox-mini6-velvet-\d{8}\.img\.gz\n", "", body, flags=re.M)
            m = re.search(r"(```\n(?:[0-9a-f]{64}  .+\n)+)`{3}", body)
            if m:
                body = body.replace(m.group(1), m.group(1) + f"{vl_sha}  {vl_asset}\n")

    # --- Android TV row: mention the built-in XR819 Wi-Fi stack (verified by image
    # reverse engineering: modules + firmware + HAL auto-load are all present)
    atv_assets = [a for a in rel.get("assets", []) if re.match(r"redbox-atv-1\.2-\d{8}\.img\.xz$", a["name"])]
    if atv_assets:
        atv_asset = atv_assets[0]["name"]
        atv_row = (
            f"| `{atv_asset}` | {human_size(atv_assets[0]['size'])} "
            "| **Android TV 9** (\u0431\u0430\u0437\u0430 LC-X6PRO-4Gddr-20190819) + Magisk root + USB Bluetooth "
            "+ **Wi-Fi XR819** (\u043c\u043e\u0434\u0443\u043b\u0438 xradio + \u043f\u0440\u043e\u0448\u0438\u0432\u043a\u0438 + \u0430\u0432\u0442\u043e\u0437\u0430\u0433\u0440\u0443\u0437\u043a\u0430 HAL \u0443\u0436\u0435 \u0432 \u043e\u0431\u0440\u0430\u0437\u0435), "
            "\u043f\u0440\u043e\u0448\u0438\u0432\u0430\u0435\u0442\u0441\u044f \u0432 eMMC \u0447\u0435\u0440\u0435\u0437 USB (\u0440\u0430\u0441\u043f\u0430\u043a\u043e\u0432\u0430\u0442\u044c \u043f\u0435\u0440\u0435\u0434 \u043f\u0440\u043e\u0448\u0438\u0432\u043a\u043e\u0439) |"
        )
        body = re.sub(r"^\| `redbox-atv-[^|\n]*\|.*\|\n", "", body, flags=re.M)
        lines = body.split("\n")
        last_row = max(i for i, l in enumerate(lines) if l.startswith("| `"))
        lines.insert(last_row + 1, atv_row)
        body = "\n".join(lines)


    api(
        f"https://api.github.com/repos/{repo}/releases/{rel['id']}",
        token,
        data={"body": body},
        method="PATCH",
    )
    print("release body updated")


def release_asset_text(rel, name, token):
    for a in rel.get("assets", []):
        if a["name"] == name:
            req = urllib.request.Request(a["url"])
            req.add_header("Authorization", f"Bearer {token}")
            req.add_header("Accept", "application/octet-stream")
            with urllib.request.urlopen(req) as r:
                return r.read().decode()
    return ""


def rel_asset_size(rel, name):
    for a in rel.get("assets", []):
        if a["name"] == name:
            return a["size"]
    return 0


if __name__ == "__main__":
    main()
