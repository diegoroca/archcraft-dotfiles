#!/usr/bin/env bash
# Módulo de polybar: icono de mando + nivel de batería.
# Lee /run/gamepad-battery/status (servicio gamepad-battery). Sin mando: no muestra nada.

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
COLORS="$DIR/../colors.ini"
FG=$(grep -m1 '^FOREGROUND' "$COLORS" | cut -d= -f2 | tr -d ' ')
RED=$(grep -m1 '^RED' "$COLORS" | cut -d= -f2 | tr -d ' ')

STATE=/run/gamepad-battery/status
[ -r "$STATE" ] || { echo ""; exit 0; }
read -r level _ < "$STATE"

PAD="󰖺"
case "$level" in
    0) echo "%{F$RED}$PAD 󰁺" ;;     # baja: todo en rojo
    1) echo "%{F$FG}$PAD 󰁾" ;;      # normal
    2) echo "%{F$FG}$PAD 󰂀" ;;      # alta
    3) echo "%{F$FG}$PAD 󰁹" ;;      # llena
    *) echo "%{F$FG}$PAD 󰂑" ;;      # aún desconocida (llega a los ~20 s)
esac
