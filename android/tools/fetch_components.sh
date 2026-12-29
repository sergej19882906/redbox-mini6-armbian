#!/bin/bash
# Скачивание компонентов ATV-образа из манифеста atv_components.env.
# Для каждого компонента: latest GitHub release (gh api), иначе FALLBACK_<NAME>.
# Результат: staging/<NAME>.apk
# Использование: bash fetch_components.sh [staging_dir]
set -euo pipefail
DIR=$(dirname "$0")
MANIFEST="$DIR/atv_components.env"
OUT=${1:-staging}
mkdir -p "$OUT"

# загрузить FALLBACK_* переменные из манифеста
while IFS='|' read -r name repo pattern dest note; do
  case "$name" in ''|\#*|FALLBACK_*) continue;; esac
  tag=$(gh api "repos/$repo/releases/latest" --jq '.tag_name' 2>/dev/null || true)
  asset=""
  if [ -n "$tag" ]; then
    asset=$(gh api "repos/$repo/releases/tags/$tag" --jq --arg re "$pattern" \
      '[.assets[] | select(.name | test($re))][0].browser_download_url // empty' 2>/dev/null || true)
  fi
  if [ -z "$asset" ]; then
    fb=$(grep -E "^FALLBACK_${name}=" "$MANIFEST" | cut -d= -f2- || true)
    if [ -n "$fb" ]; then
      case "$fb" in
        https://disk.yandex.ru/d/*)
          # публичная ссылка на файл -> прямой href через API
          path="/$(basename "$fb")"
          pkey=$(echo "$fb" | sed -E 's#(https://disk.yandex.ru/d/[^/]+).*#\1#')
          asset=$(curl -sf --retry 3 "https://cloud-api.yandex.ru/v1/disk/public/resources/download?public_key=${pkey}&path=${path}" 2>/dev/null | python3 -c "import json,sys; print(json.load(sys.stdin)['href'])" 2>/dev/null || true)
          [ -n "$asset" ] || asset="$fb"
          ;;
        *) asset="$fb" ;;
      esac
      echo "$name: GH-релиз не найден, fallback -> $asset"
    else
      echo "$name: ассет не найден в $repo (pattern $pattern) и нет fallback — ПРОПУСК" >&2
      continue
    fi
  fi
  dst="$OUT/${name}.apk"
  curl -fL --retry 3 -o "$dst" "$asset"
  echo "$name: $(basename "$asset") -> $dst ($(du -h "$dst" | cut -f1))"
done < "$MANIFEST"
