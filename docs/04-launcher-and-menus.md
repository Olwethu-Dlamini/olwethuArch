# Custom scripts: launcher, system menu, lock picture, lid

A few small scripts hold most of the hand-written behaviour.

## `sway/launcher.sh` - click-away launcher (SUPER+Space)
wofi has no "close when focus is lost" option, so this wraps it:
1. If wofi is already running, check the Sway tree for a *visible* wofi window, then
   kill wofi (`pkill`, `pkill -9` if it is still alive after 0.2s). If it was visible
   the script exits, so pressing the key or the bar button again closes the launcher
   (toggle). If it was open on another workspace or screen it is replaced, so the key
   never just "does nothing".
2. Turn `focus_follows_mouse` **off** while open, so hovering cannot steal focus;
   a `trap` restores it on exit however the script ends.
3. Start `wofi --normal-window --show drun` in the background. `wofi/config` sorts
   entries alphabetically (`sort_order=alphabetical`) instead of by launch count.
4. Subscribe to Sway window events (`swaymsg -t subscribe -m '["window"]'`),
   keep only `focus` changes that did not land on wofi, and poll them on fd
   `$events` every 0.3s. If another window takes focus, kill wofi.

## `sway/system-menu.sh` - power menu (SUPER+Escape)
A wofi `--dmenu` list: Lock, Suspend, Relaunch bar, Reload sway, Log out,
Reboot, Power off - mapped to `lock.sh`, `systemctl`, and `swaymsg`. Log out, Reboot and
Power off go through `waybar/panels/power_confirm.py`, the same "Shut down now?" card as the
Arch logo menu on the bar (`docs/05`). "Relaunch bar" is a safety hatch if Waybar misbehaves.

The bar's drop-down panels (calendar, Quick Settings, power confirm) are described in `docs/05`.
They replaced `waybar/toggle.sh`, which opened and closed pavucontrol / blueman-manager from the
bar.

## `swaylock/make-image.py` - the lock screen picture
`make-image.py [W H]` draws the swaylock background `emelda.png`: "Emelda my lala" in cream Noto
Serif bold italic with a red glow over about 140 hearts (Gruvbox reds, pinks, orange), leaving the
centre clear for the password ring. Run it after changing the text, colours, or screen size.
Until 15 Dec an animated version of this picture ran as a screensaver before the lock
(`screensaver.sh`/`screensaver.py`); it was removed because its first keys never reached
swaylock (`docs/12`).

## `sway/lock.sh` - lock the screen and keep a log
Locks like `swaylock -f` (returns once the screen is locked, and the lock outlives whatever
started it), but keeps swaylock's messages, which `-f` sends to `/dev/null`. While locked it checks
every 5 s and logs changes: whether Sway answers, which screens are on, what swaylock is waiting
for, and that keyboard or mouse input arrives (never which key). Read it with
`journalctl -t lock.sh -t swaylock -t lid.sh -t swayidle -t sway`; `docs/12` says how to use it
after a frozen lock screen.

## `sway/lid.sh` - lid close and screen wake
`lid.sh close` (Sway's lid switch) and `lid.sh wake` (swayidle's resume): the laptop panel is
disabled only when another screen is on, otherwise powered off, and stays off on wake while the
lid is shut. `lid.sh opened` sets the CPU back to balanced. Each run is logged
(`journalctl -t lid.sh`). Details in `docs/03`.

## Key cheat-sheet
`SUPER+K` pipes `sway/keys.txt` into `wofi --dmenu`, giving an on-screen
reference without any extra tooling.
