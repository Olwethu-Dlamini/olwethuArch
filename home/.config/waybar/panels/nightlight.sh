#!/bin/sh
# Night Light: tints the screen warm (orange) through gammastep. Used by the Quick Settings tile.
# Usage: nightlight.sh [toggle|on|off|status]   (no argument = toggle)
TEMP=3500  # lower = more orange, e.g. 3000; higher = milder, e.g. 4500

running() { pgrep -x gammastep >/dev/null; }

on() {
    if ! command -v gammastep >/dev/null; then
        notify-send "Night Light" "gammastep is not installed. Run: sudo pacman -S gammastep"
        exit 1
    fi
    running || setsid -f gammastep -m wayland -O "$TEMP" -P >/dev/null 2>&1
}

off() { pkill -x gammastep; }

case "${1:-toggle}" in
    on) on ;;
    off) off ;;
    toggle) if running; then off; else on; fi ;;
    status) if running; then echo on; else echo off; fi ;;
    *) echo "usage: $0 [toggle|on|off|status]" >&2; exit 2 ;;
esac
