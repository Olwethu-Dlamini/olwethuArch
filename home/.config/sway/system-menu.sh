#!/bin/sh
# Super+Esc: keyboard twin of the Arch logo menu. Log out, Reboot and Power off ask first.
confirm=~/.config/waybar/panels/power_confirm.py
choice=$(printf 'Lock\nSuspend\nRelaunch bar\nReload sway\nLog out\nReboot\nPower off' | wofi --dmenu -p System)
case "$choice" in
    Lock) ~/.config/sway/lock.sh ;;
    Suspend) systemctl suspend ;;
    "Relaunch bar") pkill -x waybar; setsid waybar >/dev/null 2>&1 & ;;
    "Reload sway") swaymsg reload ;;
    "Log out") "$confirm" logout ;;
    Reboot) "$confirm" reboot ;;
    "Power off") "$confirm" poweroff ;;
esac
