# Troubleshooting notes

- **Bar missing or frozen:** Super+Esc -> "Relaunch bar", or
  `systemctl --user restart waybar.service`.
- **Launcher will not close / mouse focus stuck off:** `launcher.sh` turns
  `focus_follows_mouse` off while open; run `swaymsg focus_follows_mouse yes`.
- **No sound keys on lock screen:** bindings need `--locked`; check `wpctl status`.
- **DNS broken after Tailscale:** compare `/etc/resolv.conf` with
  `/etc/resolv.pre-tailscale-backup.conf`.
- **Boot hangs on a data disk:** fstab entries are `nofail` with a 10s timeout,
  so it should not; check `journalctl -b -u systemd-fsck@*` for a dirty NTFS flag.
- **Scripts not executable after cloning:** NTFS drops modes; run `install.sh`.
- **Popups open in an odd spot:** they use `move position cursor`; click the bar module again after reloading.
- **Battery charges to 100% again:** conservation mode is off. To check, run
  `cat /sys/class/power_supply/BAT0/charge_types` (`[Long_Life]` means it is on). To turn it on now,
  run `echo 1 | sudo tee /sys/bus/platform/drivers/ideapad_acpi/VPC2004:00/conservation_mode`. If it
  is off after a reboot, check that `/etc/udev/rules.d/90-ideapad-conservation.rules` is installed.
- **Screen locks at 5 min with no hearts:** the screensaver failed and `screensaver.sh` locked
  instead. Run `python3 ~/.config/sway/screensaver.py` from a terminal to see the error (it needs
  `python-gobject`, `python-cairo`, `gtk3`, `gtk-layer-shell`). Press any key to close it.
- **Hearts never appear after editing the Sway config:** `swayidle` is started with `exec`, so a
  reload does not restart it. Log out and back in, or `pkill swayidle` and re-run the swayidle
  line from the config with `swaymsg exec`.
- **Pictures missing from clipboard history (Super+Ctrl+V):** check the recorder runs with
  `pgrep -af 'wl-paste --watch cliphist'`; copied pictures show up in `cliphist list` as
  `[[ binary data ... png ... ]]`. Thumbnails live in `~/.cache/cliphist-thumbs` and can be deleted
  at any time; the picker decodes them again.
- **Claude usage module shows a pause sign or nothing:** the usage endpoint answered 429 (rate
  limit; it clears on the next 300 s refresh) or Claude Code is logged out; run `claude` to log in.
  Run `~/.local/bin/claudebar` by hand to see the error.
- **File copied to a USB stick is gone after plugging it back in:** the stick was pulled out without
  Eject. exFAT writes a file's name and place in the folder separately from its contents, so pulling
  the stick before that is written loses the file, and every later plug-in logs
  `exFAT-fs (sdX1): Volume was not properly unmounted. Some data may be corrupt.` Check with
  `journalctl -k | grep -i exfat`; a pull without Eject shows in `journalctl | grep udisksd` as
  "device ... no longer exists", a proper Eject as "Powered off /dev/sdX". To check the stick without
  changing it, run `sudo fsck.exfat -n /dev/sdX1` (find the name with `lsblk`); to repair, unmount it
  and run `sudo fsck.exfat -y /dev/sdX1`, then copy the file again. Always Eject in Thunar (or
  `udisksctl power-off -b /dev/sdX`) and wait until the stick leaves the side panel before pulling
  it. When an eject finds the stick busy, Thunar runs `lsof` to name the program holding it; `lsof` is
  not installed, so it cannot say which (`journalctl | grep 'Error launching lsof'`).
- **Screen stays black and keys don't wake it (2026-11-14):** the panel is on but powered down
  (`swaymsg -t get_outputs` shows `"power": false`, `/sys/class/backlight/intel_backlight/bl_power`
  is 4). Turn it on from a terminal, SSH or omp on the phone with
  `SWAYSOCK=$(ls /run/user/1000/sway-ipc.*.sock) swaymsg 'output * power on'`, then unlock.
  Cause found: swayidle's 10-minute `output * power off` is stored for every output, and the lid
  rule's `output eDP-1 enable` brought the panel back with that stored power-off (reproduced:
  power off, disable, enable -> `active=true power=false`). Fixed the same day: opening the lid
  runs `output eDP-1 enable power on` (same test -> `power=true`), so opening and closing the lid
  now wakes it. On 14 Nov two `swaylock` processes also started in the same second (18:49:57):
  `screensaver.sh` checked for a lock and then started one, so copies running together each
  started their own. It now takes a `flock` first (3 copies at once: 1 lock with it, 3 without).
  Not explained yet: why key presses did not trigger swayidle's `resume` that evening (lid
  closed and opened twice 18:50:12-18:50:50, panel found powered off at 18:52); an hour of
  watching afterwards saw no repeat.
