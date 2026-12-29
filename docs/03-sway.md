# Sway: the heart of the customisation

File: `home/.config/sway/config`. Based on the stock Sway config but rewritten
into sections, with an **Omarchy-style keymap** (the pre-rewrite version still exists on the machine as
`~/.config/sway/config.pre-omarchy`, not mirrored here).

## Look
- Neutral palette with a purple accent (`docs/06`): focused border `#8b6cf6`, unfocused
  `#2a2a2e`, urgent `#ff5a52`. Solid `#0e0e10` wallpaper - no image to load.
- 2px borders, 6px inner / 8px outer gaps, `focus_follows_mouse yes`.
- Font: JetBrainsMono Nerd Font 10.

## Input
Touchpad: tap-to-click, natural scroll, disable-while-typing, two-finger scroll,
clickfinger clicks.

## Idle and lock (swayidle)
5 min -> swaylock; 10 min -> screens off (input turns them back on, but not the laptop panel while
the lid is shut: `lid.sh wake`); lock before sleep. Super+Ctrl+L locks straight away. Locking
first means every key typed on coming back goes into the password (the hearts screensaver that
used to come first swallowed the first keys, `docs/12`). The swaylock background is
`swaylock/emelda.png`: "Emelda my lala" over hearts, with the centre left clear for the password
ring (`docs/04`). Everything that locks runs `sway/lock.sh`, which is swaylock plus a log (`docs/04`).

## Keybindings (`$mod` = Super)
Omarchy-flavoured: `Return` terminal, `Space` launcher, `Escape`/`Alt+Space`
system menu, `S` Quick Settings, `C` calendar, `W` close, `Shift+B/F/T` browser/files/top, `Ctrl+V` clipboard
history (`clipboard.sh`: newest first, copied pictures shown as thumbnails),
`K` pops up the key cheat-sheet (`keys.txt`), numbers for workspaces,
`Tab` cycles workspaces on the current output, `Print` for screenshots (region or full screen, saved in
`~/Pictures/Screenshots` and copied to the clipboard; Super+Print region to file only).
Volume and brightness keys use `wpctl` and `brightnessctl` and work while locked
(`--locked`).

## Window rules
Settings windows opened from Quick Settings (pavucontrol, blueman, nm-connection-editor) float
near the pointer, under the bar's right side; wofi floats centred; Firefox Picture-in-Picture
floats and sticks; dialogs float. pavucontrol started from Quick Settings or the launcher is an
XWayland window (`class="pavucontrol"`) with its own title bar and ✕, so it has no Sway border.

## Autostart
polkit-gnome agent, mako, `wl-paste --watch cliphist store` (clipboard history),
`gnome-keyring-daemon` (secret store for Brave passwords), `blueman-applet` (Bluetooth pairing
agent and receiving files sent from a phone, with `bluez-obex`; its tray icon is hidden), and a
systemd user import of the Wayland environment so user services can reach the session. Waybar is
restarted through systemd on every reload (`exec_always`).

## Lid handling
logind ignores the lid (`etc/systemd/logind.conf.d/lid-ignore.conf`); Sway handles it. Closing
runs `sway/lid.sh close`: with another screen on, the internal panel `eDP-1` is disabled, so its
workspaces move to that screen; as the only screen it is just powered off, so the lock screen
stays on it and gets every key typed after the lid opens (disabling it removed the lock surface,
and keys typed before swaylock drew a new one were lost). Opening runs
`output eDP-1 enable power on`, which brings it back from either state. Result: close the lid and
keep working on an external monitor or let background jobs run. One gap: a monitor plugged in
while the lid is already shut finds the panel still in the layout (dark); open and close the lid
once.

Closing the lid also runs `powerprofilesctl set power-saver`, so agents and builds left running
with the lid shut draw less power (slower, cooler CPU); opening it sets `balanced` again.

## Monitors
The laptop panel `eDP-1` sits at the left (`pos 0 0`); the HP V214a on HDMI (`HDMI-A-1`) sits to
its right at 1920x1080 (`pos 1920 0`). The HDMI line ends in `power on` because swayidle's
`output * power off` is remembered, and without it a reload or restart could bring the monitor
back as `active` but dark. If the second screen is dark while the laptop screen works, Super+Shift+C
(reload) turns it back on.

## Known rough edges

- Popups use `move position cursor`, so they open where the bar was clicked on any resolution.
  pavucontrol is then moved 40px down so it opens below the bar instead of over it.

## Brave / Google Meet window rules
- The Meet call popup (title `Meet - ...` without the `- Brave` suffix) floats, sticky, 640x440.
- Picture-in-picture windows from Brave float and stay on every workspace.
- Brave's "is sharing your screen" bar does not accept clicks under Wayland, so a rule sends
  it to the scratchpad (hidden, share keeps running). `Super+Shift+H` toggles it.
  Since 2026-12-10 Brave runs under XWayland (`--ozone-platform=x11` in `brave-flags.conf`),
  the fix this note used to suggest; the scratchpad rule stays until a Meet share confirms the
  bar takes clicks.
