#!/usr/bin/env bash
# Laptop panel and the lid (logind ignores the lid; Sway and swayidle call this).
#   lid.sh close - lid shut: panel off, CPU to power-saver
#   lid.sh opened - lid open: CPU back to balanced (Sway itself turns the panel on)
#   lid.sh wake  - swayidle resume: every screen on, but the panel stays off while the lid is shut
# Each run logs its start, errors and the resulting screens: journalctl -t lid.sh
# The panel is disabled (removed from the layout, so its workspaces move) only when another
# screen is active. As the only screen it is just powered off: disabling it also removed
# swaylock's lock surface, and keys typed after opening the lid were dropped until swaylock
# drew a new one, so the first password lost its first letters (2026-12-15).
panel=eDP-1

exec 2> >(logger -t lid.sh)
logger -t lid.sh -- "$1: start"

panel_off() {
    if swaymsg -t get_outputs -r | jq -e --arg p "$panel" 'any(.[]; .name != $p and .active)' >/dev/null; then
        swaymsg -q output "$panel" disable
    else
        swaymsg -q output "$panel" power off
    fi
}

case "$1" in
    close)
        panel_off
        powerprofilesctl set power-saver
        ;;
    opened)
        powerprofilesctl set balanced
        ;;
    wake)
        swaymsg -q 'output * power on'
        if grep -q closed /proc/acpi/button/lid/*/state; then
            panel_off
        fi
        ;;
    *)
        echo "usage: lid.sh close|opened|wake" >&2
        exit 2
        ;;
esac
screens=$(timeout 2 swaymsg -t get_outputs -r | jq -r 'map("\(.name) active=\(.active) power=\(.power)") | join(", ")')
logger -t lid.sh -- "$1: done, $screens"
