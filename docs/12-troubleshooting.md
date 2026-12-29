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
- **Idle lock or lid change not taking effect after editing the Sway config:** `swayidle` is
  started with `exec`, so a reload does not restart it. Log out and back in, or `pkill swayidle`
  and re-run the swayidle line from the config with `swaymsg exec`.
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
- **No response after opening the lid, rebooted by hand (2026-11-17):** not a crash. The previous
  boot's journal (`journalctl -b -1`) has no kernel panic, oops, lockup, hung task, GPU error or
  OOM kill that morning, and it ends in a clean `systemctl reboot` from the Sway session at 07:44:37
  (Arch-logo left-click 07:44:26, then right-click power menu -> Reboot). Timeline: lid closed
  06:13 with agents running (the laptop keeps running, logind ignores the lid); 06:27 a TypeScript
  check ran out of Node heap and wrote a 256 MB core dump; 07:00 Wi-Fi lost when leaving home, no
  network until another Wi-Fi joined at 07:32:52; 07:33:45 USB keyboard and mouse plugged in;
  07:33:50 lid opened, Sway re-enabled the panel (waybar redrew its bar at 07:33:51); 07:33:59
  Ethernet cable plugged in but `Wired connection 1` was not brought up. From 07:34 to 07:44 the
  journal is almost empty, so the 10 minutes without response are not recorded: the kernel,
  NetworkManager and Tailscale kept running, which rules out a full hang. Not explained yet; two
  open candidates: the panel or lock screen not drawing after the lid open (like the unexplained
  part of 14 Nov above), or memory pressure (11 GiB, no swap, several agents with 3-5 GB peaks;
  a global OOM killed Brave the afternoon before). Next time, before rebooting: try Super+Esc,
  then Ctrl+Alt+F2 and log in, and run `free -h`, `cat /proc/pressure/memory` and
  `SWAYSOCK=$(ls /run/user/1000/sway-ipc.*.sock) swaymsg -t get_outputs`; that tells the two apart.
- **HDMI monitor plugged in, nothing on it (2026-11-19):** two separate problems, one after the
  other. First, the laptop did not see a monitor on the port at all:
  `cat /sys/class/drm/card1-HDMI-A-1/status` said `disconnected`, the EDID was empty
  (`wc -c < /sys/class/drm/card1-HDMI-A-1/edid` gave 0), and Sway did not list `HDMI-A-1`.
  Forcing the graphics driver to check the port again, which needs no root and changes nothing
  (`modetest -M i915 -c`), still said `disconnected`. The keyboard, mouse and Ethernet plugged
  in at 07:31 all showed up, but nothing came from the HDMI side; the same port had worked on
  18 Nov 07:37-17:04. So the fault was at the monitor end (power, input source, cable seating).
  After the user worked on the monitor end it was seen at 07:40:40 (HP V214a, 256-byte EDID).
  Second, Sway then enabled it but kept it powered off (`swaymsg -t get_outputs`:
  `HDMI-A-1 active=true power=false`). `swaymsg output HDMI-A-1 power on` turned it on at
  1920x1080, right of the laptop panel. Likely cause, not proven: the same stored power-off as
  on 14 Nov. Overnight swayidle's 10-minute `output * power off` ran, and its `resume`
  (`output * power on`) only runs on keyboard or mouse input. Opening the lid turns on only
  `eDP-1`, so the laptop panel looked awake while a newly connected output still got power-off.
  A key press or mouse move should also wake it. To check: `modetest -M i915 -c | grep HDMI`
  (`connected`?), then `swaymsg -t get_outputs` (`power`?).
- **HDMI monitor dark again (2026-12-08):** the same second state as 19 Nov. The kernel saw the
  monitor (`status` `connected`, 256-byte EDID, 1920x1080 modes) but Sway had `HDMI-A-1`
  `power=false` with no mode. Sway had also placed the laptop panel at x=3840, leaving an empty gap.
  Fixed for good in the Sway config: `output eDP-1 pos 0 0` and
  `output HDMI-A-1 mode 1920x1080 pos 1920 0 power on`. Tested: `swaymsg output HDMI-A-1 power off`,
  then `swaymsg reload`, brought it back on at 1920x1080, right of the panel. So if it is dark
  again, Super+Shift+C (reload) is the fix.
- **First password after opening the lid or coming back is wrong (fixed 2026-12-15):** pressing
  Backspace first, then typing the password, worked. Journal: `pam_unix(swaylock:auth):
  authentication failure` on 10 Dec at 07:35:07, 4 s after the lid opened, and on 13 and 14 Dec
  with no lid event, each followed by a success seconds later. Two causes, both reproduced in a
  nested headless Sway with a virtual keyboard and a stand-in for PAM (no real password used):
  1. The hearts screensaver: the first key only closed the hearts, and swaylock started about
     0.2 s later. Typing `secret` + Enter onto the hearts reached swaylock as `cret` or `ret`.
     A Backspace first closed the hearts and cost nothing. Fix: swayidle starts swaylock itself
     at 5 min; the animated hearts are gone (the same picture stays as the lock background).
  2. The lid: closing it disabled `eDP-1`, which also removed swaylock's lock surface. While no
     lock surface exists Sway drops keys, so keys typed after opening the lid, until swaylock
     drew a new one, were lost. Fix: `lid.sh close` disables the panel only when another screen
     is on; as the only screen it is powered off, so the lock surface stays and gets every key.
     Test in the headless Sway (60 keys 10 ms apart from the moment of opening, 8 runs each):
     after a disable 1 to 3 keys were lost in every run, after a power off none. A real panel
     takes longer to power up than a headless one, so likely more keys were lost on the laptop.
- **Lock picture shows but does not respond (2026-12-28, cause not found yet):** lid closed 17:04:58,
  opened 17:04:59, power button 17:05:05. The kernel was alive (the shutdown was clean), there was
  no suspend, GPU hang or OOM, and no password attempt was logged. Sway and swaylock had logged
  nothing: `swaylock -f` sends its messages to `/dev/null` and Sway's went to the console. Both now
  go to the journal (`sway/lock.sh`, and the `sway` function in `.bashrc`).
  If it happens again: press a few keys and wait 10 s. Try Ctrl+Alt+F2, log in, run
  `pkill -USR1 swaylock` (unlocks), then Ctrl+Alt+F1. If that fails, press the power button briefly;
  holding it can lose the last log lines. After a reboot:
  `journalctl -b -1 -t lock.sh -t swaylock -t lid.sh -t swayidle -t sway`.
  - `sway=stuck`: Sway itself hangs.
  - `sway=ok` and no `input reached sway` after the key presses: keyboard input or Sway's input handling.
  - `sway=ok`, input arrives, picture still frozen: swaylock, or Sway not passing it the keys.
