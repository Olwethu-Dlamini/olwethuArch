#!/usr/bin/env bash
# Idle screensaver: hearts until any input, then the lock screen.
# If the hearts fail to start or crash, the screen is locked straight away.
# One copy at a time: two copies racing past the checks below started two
# swaylocks at once (2026-11-14). swaylock inherits the lock and holds it
# until unlocked.
exec 9>"${XDG_RUNTIME_DIR:-/tmp}/sway-screensaver.lock"
flock -n 9 || exit 0
pgrep -x swaylock >/dev/null && exit 0
pgrep -f 'sway/screensaver.py' >/dev/null && exit 0
python3 "$HOME/.config/sway/screensaver.py"
pgrep -x swaylock >/dev/null || exec swaylock -f
