# What I made custom (summary)

Stock Arch plus packages is the baseline. These are the pieces that are mine:

1. **Sway config** - Omarchy-style keymap and a neutral grey + purple look on a bare Sway
   (`docs/03-sway.md`, `docs/06`).
2. **`launcher.sh`** - toggling, click-away wofi launcher driven by Sway window
   events (`docs/04`).
3. **`system-menu.sh`** and **`keys.txt`** - power menu (asks before power off) and on-screen keymap.
   **`swaylock/make-image.py`** - the "Emelda my lala" hearts picture behind the lock screen
   (`docs/04`). **`lid.sh`** - laptop panel off on lid close without losing the lock screen's
   keys (`docs/03`).
   **`clipboard.sh`** - clipboard history in wofi, newest first, copied pictures shown as
   thumbnails (`docs/03`).
4. **Waybar** - flat neutral bar with an Arch logo system menu, a drop-down calendar and a Quick
   Settings panel (Wi-Fi, Bluetooth, sound, brightness, power mode, Do Not Disturb, Night Light), all
   hand-written in Python + GTK layer-shell (`waybar/panels/`); run as a `Restart=always` user
   service, with a Claude usage module next to the tray (`claudebar`, built from source into
   `~/.local`, not a package) (`docs/05`).
5. **Lid and battery policy** - logind ignores the lid; Sway disables only the panel. A udev
   rule keeps IdeaPad conservation mode (charge stops at about 60%) on across boots (`docs/08`).
6. **fstab NTFS options** - user-owned, `nofail`, 10s timeout (`docs/01`).
7. **Networking glue** - wg0 hidden from NetworkManager, resolv.conf backup around
   Tailscale (`docs/08`).
8. **Plugin-free Neovim, framework-free bash, opinionated gitconfig** (`docs/07`).
9. **Package philosophy** - 101 listed packages, no DM/DE (`docs/02`).

## Open to-dos found during review
- Consider a display manager or a `.bash_profile` snippet to autostart Sway on tty1.
- `mpv` has little or no custom config worth mirroring yet.
- `Thunar`: only the custom "Open Terminal Here" action (`uca.xml`, runs `kitty --single-instance -d %f`). NTFS drives
  show in its sidebar because `etc/fstab` carries `x-gvfs-show`.
