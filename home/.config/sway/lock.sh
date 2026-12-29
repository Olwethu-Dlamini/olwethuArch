#!/usr/bin/env bash
# Lock the screen like `swaylock -f` (returns once locked), but keep a log: swaylock -f sends its
# own messages to /dev/null. Added after the lock picture froze on 2026-12-28.
#   journalctl -t lock.sh -t swaylock -t lid.sh -t swayidle -t sway
# While locked it records, every 5 s but only on a change:
#   sway=stuck       sway does not answer within 2 s
#   swaylock: ...    process state and kernel wait of swaylock and its password helper
#   input reached sway   keyboard, touchpad or mouse still arrive (never which key)
log() { logger -t lock.sh -- "$*"; }

watch_lock() {
    local pid=$1 outputs state previous=
    while kill -0 "$pid" 2>/dev/null; do
        if outputs=$(timeout 2 swaymsg -t get_outputs -r); then
            state="sway=ok $(jq -r 'map("\(.name) active=\(.active) power=\(.power)") | join(", ")' <<<"$outputs")"
        else
            state="sway=stuck"
        fi
        state+="; swaylock: $(ps -o pid=,stat=,wchan:24= -p "$pid" --ppid "$pid" | tr -s ' \n' ' ')"
        [[ $state == "$previous" ]] || log "$state"
        previous=$state
        sleep 5
    done
}

run_lock() {
    local pid idle status
    # swaylock writes a newline to fd 3 (our stdout) once the screen is locked.
    systemd-cat -t swaylock swaylock -d -R 3 3>&1 &
    pid=$!
    exec >/dev/null 2>&1
    log "swaylock started, pid $pid"
    watch_lock "$pid" &
    swayidle -C /dev/null timeout 2 true resume "logger -t lock.sh 'input reached sway while locked'" &
    idle=$!
    wait "$pid"
    status=$?
    kill -KILL "$idle"   # on SIGTERM swayidle runs its resume command: a false "input" entry
    log "swaylock ended, exit status $status"
}

if [[ $1 == run ]]; then
    run_lock
else
    # Own session, as swaylock -f does: the lock must outlive whatever started it.
    exec {ready}< <(exec setsid "$0" run)
    read -r -u "$ready" && log "screen is locked"
fi
