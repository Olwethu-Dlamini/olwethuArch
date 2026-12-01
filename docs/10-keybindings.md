# Keybinding reference (from the Sway config)

`Super` = `$mod`. Verified against `home/.config/sway/config`.

## Apps
| Keys | Action |
|---|---|
| Super+Return | kitty terminal (one shared process for all windows) |
| Super+Space | launcher (`launcher.sh`) |
| Super+Esc / Super+Alt+Space | system menu (Log out, Reboot, Power off ask first) |
| Super+S | Quick Settings: Wi-Fi, Bluetooth, sound, brightness, power mode, Do Not Disturb |
| Super+C | calendar |
| Super+K | key cheat-sheet |
| Super+Shift+B / F / T | Firefox / Thunar / top in kitty |
| Super+Shift+N | Wi-Fi network list (the Quick Settings Wi-Fi page) |
| Super+Ctrl+V | clipboard history, newest first, pictures as thumbnails (`clipboard.sh`: cliphist + wofi) |
| Super+Ctrl+L | lock |
| Super+Shift+C | reload Sway |
| Super+, / Super+Shift+, | dismiss one / all notifications |

## Windows and layout
| Keys | Action |
|---|---|
| Super+W | close |
| Super+F | fullscreen |
| Super+Shift+Space | toggle floating (Super+V now pastes in kitty and foot) |
| Super+J | toggle split direction |
| Super+G | toggle tabbed/split |
| Super+Arrows / +Shift | focus / move |
| Super+- , = (+Shift) | shrink/grow width (height) by 100px |

## Workspaces
Super+1..0 go, Super+Shift+1..0 send. Tab / Shift+Tab / Ctrl+Tab for
next / previous / back-and-forth; Super+scroll cycles.

## Hardware keys
Volume, mic mute, and brightness keys work on the lock screen (`--locked`). Volume keys go up
to 150% (boost), the same limit as the Quick Settings slider and pavucontrol.
Print: region, saved to `~/Pictures/Screenshots` and copied to the clipboard as
`image/png`; Shift+Print: full screen, same; Super+Print: region to file only.
Paste a screenshot into a chat or other image-aware app with plain Ctrl+V (not Ctrl+Shift+V).
Super+Shift+H shows/hides Brave's Meet "sharing your screen" bar.
