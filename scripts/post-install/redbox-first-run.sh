#!/bin/bash
# First-run автонастройка Redbox Mini 6 (v1) в Armbian-образах.
# Идемпотентен: безопасно запускать повторно. Всё best-effort — падение одного
# пункта не мешает остальным. Ставится в образ scripts/inject-first-run.sh.
set -u
LOG_TAG=redbox-first-run
log() { logger -t "$LOG_TAG" "$1"; echo "redbox-first-run: $1"; }

# --- 1. zram-swap (критично на 1 ГБ RAM) ------------------------------------
setup_zram() {
    if [ -x /usr/sbin/armbian-zram-config ] || [ -f /etc/default/armbian-zram-config ]; then
        # штатный механизм Armbian: конфиг, который читает armbian-zram-config
        if [ ! -f /etc/default/armbian-zram-config ]; then
            cat > /etc/default/armbian-zram-config <<'EOF'
# Redbox Mini 6: zram обязателен на 1 ГБ RAM
ALGO=zstd
PERCENT=50
EOF
            log "zram: wrote /etc/default/armbian-zram-config (zstd, 50%)"
        fi
        systemctl enable --now armbian-zram-config.service >/dev/null 2>&1 || true
    fi
    # fallback: если zram-swap так и не поднялся — поднимаем вручную
    if ! swapon --show=NAME 2>/dev/null | grep -q '^/dev/zram'; then
        if modprobe zram num_devices=1 >/dev/null 2>&1 && [ -b /dev/zram0 ]; then
            echo zstd > /sys/block/zram0/comp_algorithm 2>/dev/null || true
            size=$(( $(awk '/MemTotal/{print $2}' /proc/meminfo) * 1024 / 2 ))
            echo "$size" > /sys/block/zram0/disksize 2>/dev/null || true
            mkswap /dev/zram0 >/dev/null 2>&1 && swapon -p 10 /dev/zram0 2>/dev/null \
                && log "zram: manual /dev/zram0 swap on (50% RAM)" \
                || log "zram: manual setup failed"
        fi
    else
        log "zram: swap already active"
    fi
}

# --- 2. HDMI-CEC reinit после вкл/выкл ТВ ------------------------------------
setup_cec() {
    /usr/local/sbin/redbox-cec-reinit.sh || true
}

# --- 3. ИК-пульт: гарантируем, что карта применена ---------------------------
setup_ir() {
    command -v ir-keytable >/dev/null 2>&1 || return 0
    if [ -d /sys/class/rc/rc0 ]; then
        # DTB задаёт linux,rc-map-name = "rc-tanix-tx5max"; применяем её явно,
        # если ядро карту ещё не подхватило
        if ! ir-keytable -s rc0 2>/dev/null | grep -q 'rc-tanix-tx5max'; then
            for map in /lib/udev/rc_keymaps/rc-tanix-tx5max.toml /etc/rc_keymaps/rc-tanix-tx5max.toml; do
                if [ -f "$map" ]; then
                    ir-keytable -c -w "$map" -s rc0 >/dev/null 2>&1 \
                        && log "ir: applied $(basename "$map")" || true
                    break
                fi
            done
        fi
    fi
}

setup_zram
setup_cec
setup_ir
log "done"
exit 0
