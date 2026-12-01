# Theming

Since 1 Dec 2026 the desktop follows macOS / GNOME dark mode instead of Gruvbox: neutral greys,
one text colour, and purple as the only accent. Red is kept for real alarms (urgent
notifications, a nearly empty battery, a failed Wi-Fi join).

| Role | Colour | Used for |
|---|---|---|
| bar | `#121214` | Waybar background |
| surface | `#1c1c1f` | panels, menus, notifications, launcher, window backgrounds |
| tile / tile_hover | `#2a2a2e` / `#35353a` | buttons, hover, the current workspace |
| fg / muted / faint | `#f2f2f5` / `#9a9aa3` / `#55555d` | text, quiet figures, things that are off |
| accent / accent_hi | `#8b6cf6` / `#a58cff` | tiles that are on, sliders, today, focused window border |
| critical | `#ff5a52` | urgent notifications, battery at 12% or less |

The palette lives once in `waybar/colors.css` (GTK `@define-color`); Waybar's `style.css` imports
it and the panels in `waybar/panels/` load it. Sway, wofi and mako cannot read GTK CSS, so they
carry the same hex values.

| Component | Look |
|---|---|
| Sway | 2px purple border on the focused window, dark grey on the rest; solid `#0e0e10` background |
| Waybar + panels | `docs/05`; rounded 8-16px corners, soft shadow under the panels |
| wofi | `#1c1c1f` card with a 1px hairline border, purple selection |
| mako | `#1c1c1fee`, hairline border, 14px corners, red border and no timeout for urgent ones; a `do-not-disturb` mode hides everything |
| kitty, foot, swaylock | unchanged (Gruvbox terminal colours, the Emelda lock image) |

Fonts: **Adwaita Sans** (GNOME's interface font, package `adwaita-fonts`) for text in the bar,
panels, launcher and notifications; **JetBrainsMono Nerd Font** for icons (Pango falls back to
it for the glyphs) and in the terminals and Sway titles.
