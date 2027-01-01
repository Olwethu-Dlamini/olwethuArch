# Changelog

- 2026-10-26: initial documented mirror of the <hostname> install (configs, packages, docs, install.sh).
- 2026-10-26 (later): screenshot keys now save a file and copy a real `image/png`; Super+V pastes in
  foot; launcher closes when another window is clicked; Brave Meet windows float and the
  "sharing your screen" bar is hidden in the scratchpad (Super+Shift+H); Thunar "Open Terminal
  Here" uses foot; NTFS drives visible in Thunar via `x-gvfs-show`.
- 2026-10-31: sync of 26-30 Oct changes. Waybar gets an app-launcher button and a volume slider
  (5% scroll steps); the launcher replaces a wofi left open on another workspace and lists apps
  alphabetically; pavucontrol opens below the bar; foot uses `[colors-dark]` (foot 1.28 removed
  `[colors]`) and opens links with Ctrl+Shift+O; Kate is the default text editor; reflector picks
  the 10 fastest ZA/DE/NL mirrors; .NET SDK env in bash; Bitbucket credential setup in gitconfig;
  6 new packages and the kit's weekly push timer listed.
- 2026-11-01: battery conservation mode back on (charge stops at about 60% instead of 100%); a
  udev rule turns it on again at every boot because the EC had dropped the setting.
- 2026-11-01 (later): after 5 min idle an "Emelda my lala" screensaver with bubbling hearts shows;
  any input swaps it for swaylock, whose background is now the same text and hearts as a still
  image. The screensaver's Python/GTK libraries are listed in the package file.
- 2026-11-04: clipboard history (Super+Ctrl+V) shows copied pictures as thumbnails instead of a
  "binary data" line and lists the newest copy first (it was sorted alphabetically: 1, 10, 100 ...).
- 2026-11-06: sync of 3-6 Nov changes. Waybar shows only the Wi-Fi icon (network name and
  signal on hover); a click on it opens nmtui in a floating foot window, a right-click
  nm-connection-editor. Sway starts the nm-applet tray icon that lists networks in range, and
  Super+Shift+N opens nmtui. `.xlsx` files open in LibreOffice Calc; `libreoffice-fresh` is
  listed in the package file.
- 2026-11-06 (later): the bar's own Wi-Fi module is gone (it duplicated the tray icon). The
  nm-applet tray icon is now the one Wi-Fi control (click lists networks in range); Super+Shift+N
  still opens nmtui.
- 2026-11-06 (later): Claude usage is back on the bar, as on Omarchy: `custom/claudebar` just left
  of the tray shows the session %, the tooltip the session/weekly/per-model limits, click opens
  claude.ai/settings/usage. It is `claudebar` 0.10.7 built from source into `~/.local`; `curl`
  added to the package file.
- 2026-11-10: memory recorded in the hardware doc (12 GB: 4 GB + 8 GB DDR4-2667, no swap), with how
  to tell a real out-of-memory crash from a capped build. Measured: no whole-laptop out-of-memory
  kill since the 2026-11-06 18:22 boot (3.5 days), against 3 in the 11 days before (Brave killed on
  28 Oct, 29 Oct and 6 Nov). Every boot in the journal (since 24 Oct) saw the same 12 GB, so the log
  does not show what changed.
- 2026-11-10 (later): kitty replaces foot as the default terminal, because foot cannot open links
  with a click. Super+Return, Super+Shift+T, the Super+Shift+N Wi-Fi window and Thunar's "Open
  Terminal Here" all use kitty, and Super+Return windows share one process to save memory.
  `kitty.conf` keeps foot's font, padding, opacity, Gruvbox colours and Super+V paste. A click
  opens a link; inside agent CLIs, Shift+click. foot stays installed as a fallback.
- 2026-11-12: the battery sat at 100% for days unnoticed: the 1 Nov udev rule was in the repo but
  never copied to `/etc`, so conservation mode stayed off. The bar now shows a red "no 60% cap"
  next to the battery whenever conservation mode is off (`custom/battery-cap`, checked every 60 s);
  the tooltip has the command that turns it on.
- 2026-11-12 (later): closing the lid now also switches the CPU to the `power-saver` profile, so
  agents left running with the lid shut use less power; opening it sets `balanced` again. The
  panel still turns off and the laptop keeps running as before.
- 2026-11-13: the bar's red "no 60% cap" warning is gone again; conservation mode is on and its
  udev rule is now installed in `/etc`, so the battery stops at about 60%.
- 2026-11-13 (later): right-click on the Arch logo at the left of the bar opens the power menu
  (Lock, Suspend, Reboot, Power off ...), the same menu as Super+Esc; left-click still opens the apps.
- 2026-11-13 (later): a leaf next to the battery icon on the bar shows that conservation mode (the
  60% cap) is on. The battery is now `custom/battery` (`waybar/battery.sh`), because the built-in
  module cannot read `charge_types`; icons, % and the yellow/red low-battery colours are unchanged.
- 2026-11-13 (later): the leaf is gone; the battery on the bar turns aqua instead while the 60% cap
  is on (the low-battery yellow and red still take over).
- 2026-11-14: opening the lid now always turns the screen back on. After the 10-minute idle
  switch-off, a lid close and open had brought the panel back still powered off, so it stayed
  black. The idle screensaver also starts only one lock screen now (two had started at once).
- 2026-11-16: sync of 9-11 Nov changes. `.docx` files open in LibreOffice Writer (Kate second)
  and PDFs in Firefox; bash loads ollagi's agent wrapper when it is installed, so `claude` and
  `omp` typed in a terminal also show on the phone.
- 2026-11-16 (later): `ls` shows the NTFS drives under `/media` in the normal bold-blue directory
  colour; they mount as 777, so they got the "other-writable" blue on green, which was unreadable.
- 2026-11-17: the laptop gave no response for about 10 minutes after the lid was opened and was
  rebooted from the power menu. The journal shows no crash; the timeline and the two open
  candidates (screen not waking, memory pressure with no swap) are in `docs/12-troubleshooting.md`.
- 2026-11-19: HDMI monitor showed nothing. At first the laptop saw no monitor on the port (fixed at
  the monitor end); once it was seen, Sway kept it powered off, likely the stored idle power-off
  from overnight; `swaymsg output HDMI-A-1 power on` turned it on. Details in
  `docs/12-troubleshooting.md`.
- 2026-11-19 (later): `.json` files can be opened with Kate (added 16 Nov on the laptop, now in the
  repo).
- 2026-12-01: new look modelled on macOS / GNOME: neutral greys, one purple accent, Adwaita Sans,
  no colour per module. The Arch logo drops a system menu (Apps, Quick Settings, Sleep, Restart,
  Shut Down, Lock Screen, Log Out); Restart, Shut Down and Log Out ask first, from the menu and
  from Super+Esc. Clicking the clock drops a real calendar (month grid, today in purple, ‹ › and
  scroll for months, Today button). Wi-Fi, Bluetooth, volume and battery sit in one group that
  opens one Quick Settings panel: Wi-Fi, Bluetooth, Power Mode and Do Not Disturb tiles, volume
  and brightness sliders, network/device/output lists behind the arrows. Bluetooth off shows a
  pale logo. The nm-applet and blueman tray icons (the signal bars and the blue logo in the
  corner) and the pink volume slider are gone; `toggle.sh` is removed. Sway borders, wofi and
  mako use the same palette; mako has a Do Not Disturb mode. New keys: Super+S Quick Settings,
  Super+C calendar; Super+Shift+N opens the Quick Settings Wi-Fi page instead of nmtui.
- 2026-12-01 (later): volume boost is back: the Quick Settings slider, the volume keys and
  scrolling on the bar icon go to 150% (pavucontrol's limit), with a tick at 100% and the % shown
  next to the slider. Quick Settings pages have a ✕ close button next to the back arrow.
- 2026-12-01 (later): the main Quick Settings page and the calendar get their own ✕ close button
  too, so every panel can be closed with a click on it.
- 2026-12-01 (later): pavucontrol (Playback / Recording / Output Devices) gets a title bar with a
  ✕ close button: Quick Settings and the launcher start it under XWayland, where GTK draws its own
  title bar (Sway's server-side decorations draw none on Wayland).
- 2026-12-08: the HDMI monitor (HP V214a) is fixed in the Sway config at 1920x1080 right of the
  laptop panel, always with `power on`. It had come up dark again, still powered off after
  swayidle's screen-off. If it is dark, Super+Shift+C (reload) turns it on. Details in
  `docs/12-troubleshooting.md`.
- 2026-12-14: sync of 10 Dec changes. Waybar shows the microphone left of CPU: click mutes or
  unmutes, scroll sets its level, purple while muted. Brave runs under XWayland
  (`--ozone-platform=x11`), the fix suggested for Meet's unclickable sharing bar. Kate opens
  `.ics` calendar files. `rsync`, `wget` and `wimlib` are in the package file, and the ollagi
  user service in the enabled units.
- 2026-12-15: sync of 14 Dec changes. `blueman-applet` starts with Sway, for Bluetooth pairing and
  receiving files sent from a phone (`bluez-obex`, now in the package file); its tray icon stays
  hidden.
- 2026-12-15 (later): the first password typed after opening the lid or coming back to the
  screen is no longer wrong (Backspace first is not needed any more). The screen now locks
  straight away at 5 min; the moving hearts screensaver is gone because it swallowed the first
  keys, and the same hearts picture stays behind the lock screen. Closing the lid with no other
  screen only powers the panel off, so the lock screen keeps every key typed after opening it.
  Details in `docs/12-troubleshooting.md`.
- 2026-12-22: Quick Settings has a Night Light tile that tints the screen warm (3500 K) with
  `gammastep`, a new package.
- 2026-12-25: FIFA 18 plays fullscreen at about 45 fps in a match (it was 6-13 and froze).
  `~/fifa18.sh` starts it under Wine + DXVK inside gamescope: the game draws 1280x720 (its
  minimum) and gamescope stretches it to the panel. It runs in its own systemd scope, so the
  ollagi RAM watcher can no longer pause it with an agent session. Its graphics settings
  (low, no anti-aliasing, DX11, fullscreen) are in the prefix's `fifasetup.ini`; only the saves
  folder is linked to the Windows `Documents\FIFA 18`. `~/fifa-boost.sh` (run once, needs sudo)
  installs gamescope, sets the performance power profile, and adds
  `etc/tmpfiles.d/fifa-power.conf`, which raises the firmware power cap from 10/12 W to
  20/25 W at every boot (graphics clock 550 -> 1100 MHz). In Sway the game window keeps the
  workspace/launcher shortcuts and stops the 5 min lock and 10 min screen-off while it is on
  screen, because gamepad input does not count as activity. Wine's OpenGL renderer is faster
  but hangs the GPU on this chip; DXVK has not.
- 2026-12-28: the lock screen, idle timer, lid script and Sway now log to the journal, to find out
  why the lock picture stopped responding after the lid was opened that day. Everything that locks
  runs `sway/lock.sh`. This does not fix the freeze; how to read the log and unlock from a console
  is in `docs/12-troubleshooting.md`.
- 2027-01-01: raise the UPower hibernate threshold from 10% to 30% battery, with low and
  critical warnings at 40% and 35%.
