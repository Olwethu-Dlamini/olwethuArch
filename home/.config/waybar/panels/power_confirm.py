#!/usr/bin/env python3
"""Asks before the laptop shuts down, restarts or logs out: power_confirm.py poweroff|reboot|logout.

Cancel has the keyboard focus, so a stray Enter never powers off; Esc or a click outside cancels.
"""
import sys

sys.dont_write_bytecode = True  # keep ~/.config free of __pycache__
from common import Gtk, Panel, button, claim, glyph, label, spawn  # noqa: E402

ACTIONS = {
    "poweroff": (0xF0425, "Shut down now?", "Your laptop will power off.", "Shut Down",
                 ("systemctl", "poweroff")),
    "reboot": (0xF0709, "Restart now?", "Your laptop will restart.", "Restart",
               ("systemctl", "reboot")),
    "logout": (0xF0343, "Log out now?", "Sway closes and you return to the login screen.", "Log Out",
               ("swaymsg", "exit")),
}

CSS = """
.confirm { min-width: 300px; padding: 22px; }
.confirm .badge { font-family: "JetBrainsMono Nerd Font Propo"; font-size: 26px; color: @accent_hi;
                  background: alpha(@accent, 0.16); border-radius: 999px; min-width: 52px; min-height: 52px; }
.confirm button { padding: 8px 18px; }
"""


class Confirm(Panel):
    def __init__(self, action):
        icon, title, body, verb, self.command = ACTIONS[action]
        super().__init__("confirm", centered=True, css=CSS)

        badge = label(glyph(icon), "badge", xalign=0.5)
        badge.set_halign(Gtk.Align.CENTER)
        self.card.pack_start(badge, False, False, 4)
        self.card.pack_start(label(title, "title", xalign=0.5), False, False, 8)
        self.card.pack_start(label(body + "\nUnsaved work in open apps may be lost.", "sub", xalign=0.5),
                             False, False, 0)

        row = Gtk.Box(spacing=8, homogeneous=True)
        row.set_margin_top(18)
        self.cancel = button("Cancel", "filled", self.close_panel)
        row.pack_start(self.cancel, True, True, 0)
        row.pack_start(button(verb, "primary", self.confirm), True, True, 0)
        self.card.pack_start(row, False, False, 0)

    def on_shown(self):
        self.cancel.grab_focus()

    def confirm(self):
        spawn(*self.command)
        self.close_panel()


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ACTIONS:
        sys.exit(f"usage: {sys.argv[0]} {'|'.join(ACTIONS)}")
    if claim("confirm", toggle=False):
        Confirm(sys.argv[1]).run()
