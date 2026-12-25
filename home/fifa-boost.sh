#!/usr/bin/env bash
# One-time FIFA speed-up for this IdeaPad (Intel UHD, firmware power cap 10 W / 12 W).
# Applies now and at every boot. Undo: sudo rm /etc/tmpfiles.d/fifa-power.conf && reboot
set -euo pipefail

CONF=/etc/tmpfiles.d/fifa-power.conf

# gamescope: the game renders at 720p, gamescope stretches it to full screen (fifa18.sh uses it).
sudo pacman -S --needed --noconfirm gamescope

# Same content as olwethuArch's etc/tmpfiles.d/fifa-power.conf: change both together.
sudo tee "$CONF" >/dev/null <<'EOF'
# Power cap 20 W sustained / 25 W burst (firmware default 10 / 12 starves CPU and GPU).
w /sys/class/powercap/intel-rapl-mmio:0/constraint_0_power_limit_uw - - - - 20000000
w /sys/class/powercap/intel-rapl-mmio:0/constraint_1_power_limit_uw - - - - 25000000
# Give the GPU 5 s instead of 0.64 s before the kernel resets a busy game as "hung".
w /sys/class/drm/card*/engine/rcs0/preempt_timeout_ms - - - - 5000
EOF
sudo systemd-tmpfiles --create "$CONF"

powerprofilesctl set performance

rapl=/sys/class/powercap/intel-rapl-mmio:0
echo "Power cap: $(( $(cat $rapl/constraint_0_power_limit_uw) / 1000000 )) W / $(( $(cat $rapl/constraint_1_power_limit_uw) / 1000000 )) W"
echo "GPU preempt timeout: $(cat /sys/class/drm/card*/engine/rcs0/preempt_timeout_ms) ms"
echo "Power profile: $(powerprofilesctl get)"
