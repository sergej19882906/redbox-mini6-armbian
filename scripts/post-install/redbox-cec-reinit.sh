#!/bin/bash
# Best-effort переинициализация HDMI-CEC адаптера H6 (dw-hdmi-cec).
# Известная особенность: после выкл/вкл ТВ CEC может ожить только после
# переоткрытия устройства. Вызывается udev при появлении /dev/cec* и при первом старте.
set -u
LOG_TAG=redbox-cec

[ -e /dev/cec0 ] || exit 0
command -v cec-client >/dev/null 2>&1 || exit 0

logger -t "$LOG_TAG" "reinit: poking CEC adapter"
# scan заставляет cec-client открыть адаптер заново и перераспределить логадрес
timeout 10 bash -c "echo 'scan' | cec-client -s -d 1" >/dev/null 2>&1 || true
exit 0
