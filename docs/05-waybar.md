# Waybar

Files: `waybar/config.jsonc`, `waybar/style.css`, `waybar/colors.css`, `waybar/arch-menu.xml`,
`waybar/battery.sh`, `waybar/panels/`, `systemd/user/waybar.service`.

Modelled on macOS / GNOME: one dark bar, one text colour, grey for anything inactive, purple as
the only accent, red only for a nearly empty battery. 30px tall, flat, full width.

- **Layout:** Arch logo, workspaces and sway mode on the left; the clock in the centre; on the
  right the microphone, CPU, memory and Claude usage in grey, the tray, a moon while Do Not
  Disturb is on, and the status group: Wi-Fi, Bluetooth, volume and battery.
- **Microphone (`wireplumber#mic`):** the default input; a click mutes or unmutes it
  (`wpctl set-mute @DEFAULT_AUDIO_SOURCE@ toggle`), scroll changes its level in 5% steps, the
  tooltip shows the %. The icon turns purple while muted.
- **Arch logo:** left-click drops a system menu like the Apple menu (`arch-menu.xml`, Waybar's
  built-in `menu`): Apps, Quick Settings, Sleep, Restart, Shut Down, Lock Screen, Log Out.
  Restart, Shut Down and Log Out ask first (`panels/power_confirm.py`; Cancel has the focus, so a
  stray Enter does nothing). Right-click opens the app launcher, same as Super+Space.
- **Clock:** click (or Super+C) drops the calendar (`panels/calendar_panel.py`): today's date
  in large type, a month grid with today in purple, ‹ › and scroll to change month, a Today
  button, and a line about the picked day ("in 15 days · Week 51"); ✕ at the top right closes
  it. Keys: arrows move a day or a week, Page Up/Down a month, T or Home back to today.
- **Status group:** a click on any of the four icons (or Super+S) opens Quick Settings
  (`panels/quick_settings.py`): battery and lock/power/✕ (close) buttons on top; Wi-Fi, Bluetooth, Power
  Mode, Do Not Disturb and Night Light tiles; volume and brightness sliders with their %; a media row while
  something plays. Volume goes to 150% like pavucontrol: a tick marks 100%, and past it the
  figure turns purple (boost). The arrow on the Wi-Fi tile lists networks in range (saved ones
  connect at once, new secured ones ask for the password inline); the Bluetooth arrow lists
  paired devices (click to connect or disconnect); the volume arrow picks the output and input
  device. Every page has ‹ (back) and ✕ (close) at the top, and links to the full tool
  (nm-connection-editor, blueman-manager, pavucontrol). Right-click Wi-Fi or Bluetooth opens its
  page directly; right-click volume mutes; scroll on volume changes it in 5% steps, up to 150%.
- **pavucontrol's close button:** Sway offers server-side decorations, so on Wayland GTK draws
  no title bar and Sway draws only a border: no ✕. "Sound Settings…" (and the launcher) start it
  through `~/.local/share/applications/org.pulseaudio.pavucontrol.desktop`, which runs
  `env GDK_BACKEND=x11 GTK_CSD=1 pavucontrol`: under XWayland GTK draws its own title bar.
  `gtk-4.0/settings.ini` sets `gtk-decoration-layout=:close`, since Sway cannot minimise or
  maximise. blueman-manager and nm-connection-editor are GTK 3 and stay without a title bar under
  XWayland too; close them with Super+W.
- **Icons:** Wi-Fi shows its signal in 4 steps; Bluetooth keeps the same logo, pale when off,
  with dots when a device is connected; volume and Wi-Fi turn pale when muted or off.
- **Tray:** only apps that bring their own icon. nm-applet is no longer started (Quick Settings
  lists the networks); blueman keeps running for its pairing agent, but its icon is hidden with
  `"ignore-list": ["blueman"]`.
- **Do Not Disturb:** the tile switches mako to its `do-not-disturb` mode (notifications are kept
  but not shown) and sends Waybar signal 9, so `custom/dnd` shows or hides the moon; a click on
  the moon turns it off.
- **Night Light:** the tile runs `panels/nightlight.sh toggle`, which starts or stops `gammastep`
  to tint the screen warm at a fixed 3500 K (`TEMP` in the script; lower is more orange). It stays
  on until switched off; there is no sunset schedule.
- **Claude usage (`custom/claudebar`):** the Claude icon and the current session %, from
  `~/.local/bin/claudebar` (https://github.com/mryll/claudebar, 0.10.7, built from source). The
  tooltip shows the session, weekly and per-model limits. It refreshes every 300 s, the minimum,
  because the usage endpoint rate-limits; click opens https://claude.ai/settings/usage. It reads
  the Claude Code login on the machine, so `claude` must be logged in (a ⚠ means the token could
  not be refreshed); it needs `curl` and `jq`.
- **Battery (`custom/battery`):** `waybar/battery.sh` replaces the built-in battery module,
  which cannot see `charge_types`. Every 30 s it prints the battery icon (a bolt while charging)
  and the %, and adds the class `eco` while conservation mode is on (`[Long_Life]`, the 60% cap,
  `docs/08`), which turns the battery purple. The tooltip shows the % and status, plus a line when
  the cap is on.
- **Colours:** `colors.css` holds the palette (`@define-color`), imported by `style.css` and
  loaded by every panel, so the bar and its panels cannot drift apart (`docs/06`).
- **Run as a service:** instead of `exec waybar` in Sway, a user unit with
  `Restart=always` keeps it alive. Sway's `exec_always systemctl --user restart
  waybar.service` makes a config reload also reload the bar.
- **Evolution:** started as a floating, rounded, spaced bar showing the window title; then a
  flat Gruvbox bar with a colour per module, a pink volume slider and nm-applet/blueman tray icons;
  since 1 Dec 2026 the neutral bar with the Arch menu, calendar and Quick Settings panels.
- **Paths:** commands use `~/.config/...` (Waybar runs them through a shell), so the config has no
  user-specific paths.

## The panels (`waybar/panels/`)

Python + GTK3 + gtk-layer-shell (`python-gobject`, `gtk-layer-shell`), no extra toolkit.
`common.py` holds what they share:

- Each panel is a transparent full-screen layer-shell window on the overlay layer with one card
  on it. A click outside the card (the bar included) or Esc closes it, like a menu.
- One panel at a time: each writes `$XDG_RUNTIME_DIR/waybar-panel-<name>.pid`; starting a panel
  sends SIGTERM to any other, and starting the open one again only closes it (toggle).
- Closing is `os._exit`: GTK's teardown can hang on its image-loader threads, and worker
  threads may still be waiting on nmcli. A Python `signal.signal` handler takes SIGTERM;
  `GLib.unix_signal_add` swallowed the first SIGTERM here.
- Slow commands (nmcli rescans, bluetoothctl connects) run on worker threads; results come back
  to GTK through `GLib.idle_add`.
- Quick Settings re-reads the state every 3 s while its main page is open (about 0.2 s of work).
  Power profiles are read over D-Bus because `powerprofilesctl` costs 0.3 s of CPU per call.
- `BAR_HEIGHT` in `common.py` must match `"height"` in `config.jsonc`; the cards drop 6px below it.

Tools it calls: `nmcli`, `bluetoothctl`, `rfkill`, `wpctl`, `pactl`, `brightnessctl`, `makoctl`,
`playerctl` (media row; hidden without it), `sway/lock.sh`, `systemctl`, `swaymsg`.
