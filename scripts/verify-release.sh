#!/usr/bin/env bash
# Проверка скачанных образов по контрольным суммам.
#
# Использование:
#   bash scripts/verify-release.sh <файл-или-папка> [ещё-файлы...]
#
# Где искать сумму для каждого файла (в порядке приоритета):
#   1. одноимённый .sha256 рядом с файлом (например, redbox-...-20261206.sha256);
#   2. любой *.sha256 в папке файла со строкой про имя этого файла;
#   3. checksums/ этого репозитория (если скрипт запущен из клона).
#
# Проверяются: *.img, *.img.xz, *.zip, *.tar.gz, *.apk
# Зависимости: sha256sum (или shasum на macOS), awk, grep.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CHECKSUMS_DIR="$SCRIPT_DIR/../checksums"

sha256_cmd() {
	if command -v sha256sum >/dev/null 2>&1; then
		echo "sha256sum"
	elif command -v shasum >/dev/null 2>&1; then
		echo "shasum -a 256"
	else
		echo "ERROR: neither sha256sum nor shasum found" >&2
		return 1
	fi
}

SHA256="$(sha256_cmd)"

# Ищет ожидаемую сумму для файла $1; печатает "<hash> <source>" или возвращает 1.
expected_for() {
	local f="$1" base dir line src
	base="$(basename "$f")"
	if [ -f "$f.sha256" ]; then
		src="$f.sha256"
	elif [ -f "${f}.sha256.txt" ]; then
		src="${f}.sha256.txt"
	else
		dir="$(cd "$(dirname "$f")" && pwd)"
		src="$(grep -l -F "$base" "$dir"/*.sha256 "$dir"/*.sha256.txt 2>/dev/null | head -1 || true)"
		if [ -z "$src" ] && [ -d "$CHECKSUMS_DIR" ]; then
			src="$(grep -l -F "$base" "$CHECKSUMS_DIR"/*.sha256 2>/dev/null | head -1 || true)"
		fi
	fi
	[ -n "$src" ] || return 1
	line="$(awk -v b="$base" '$2 == b { print $1; exit }' "$src")"
	[ -n "$line" ] || return 1
	printf '%s %s\n' "$line" "$src"
}

check_file() {
	local f="$1" base have want exp
	base="$(basename "$f")"
	exp="$(expected_for "$f")" || {
		echo "SKIP  $base (нет контрольной суммы)"
		return 0
	}
	want="$(echo "$exp" | awk '{print $1}')"
	have="$($SHA256 "$f" | awk '{print $1}')"
	if [ "$want" = "$have" ]; then
		echo "OK    $base"
	else
		echo "FAIL  $base (ожидалось $want, получено $have; сумма из $(echo "$exp" | awk '{print $2}'))"
		return 1
	fi
}

if [ "$#" -lt 1 ]; then
	echo "Использование: $0 <файл-или-папка> [ещё-файлы...]" >&2
	exit 2
fi

rc=0
checked=0
for arg in "$@"; do
	if [ -d "$arg" ]; then
		shopt -s nullglob
		for f in "$arg"/*.img "$arg"/*.img.xz "$arg"/*.zip "$arg"/*.tar.gz "$arg"/*.apk; do
			check_file "$f" || rc=1
			checked=$((checked + 1))
		done
	elif [ -f "$arg" ]; then
		check_file "$arg" || rc=1
		checked=$((checked + 1))
	else
		echo "FAIL  $arg: нет такого файла или папки"
		rc=1
	fi
done

if [ "$checked" -eq 0 ]; then
	echo "Образов для проверки не найдено."
	exit 2
fi

if [ "$rc" -eq 0 ]; then
	echo "Итог: все проверки пройдены ($checked файл(ов))."
else
	echo "Итог: ЕСТЬ ОШИБКИ — файл повреждён или подменён, не прошивайте его." >&2
fi
exit "$rc"
