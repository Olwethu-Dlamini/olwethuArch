#!/usr/bin/env python3
"""Calendar that drops from the clock: month grid, today in purple, pick any day.

Mouse: click a day, scroll or the arrows to change month, Today to jump back.
Keys: arrows move a day/week, Page Up/Down a month, T or Home back to today, Esc closes.
"""
import calendar
import datetime as dt
import sys

sys.dont_write_bytecode = True  # keep ~/.config free of __pycache__
from common import Gdk, GLib, Gtk, Panel, button, claim, css_class, glyph, label  # noqa: E402

CHEV_L, CHEV_R, CLOSE = glyph(0xF0141), glyph(0xF0142), glyph(0xF0156)

CSS = """
.calendar { min-width: 320px; }
.calendar .weekday { color: @muted; font-size: 11px; font-weight: 600; }
.calendar button.day { min-width: 34px; min-height: 34px; padding: 0; border-radius: 999px; }
.calendar button.day label { font-feature-settings: "tnum"; }
.calendar button.day.other label { color: @faint; }
.calendar button.day.selected { background: @tile_hover; }
.calendar button.day.today { background: @accent; }
.calendar button.day.today label { color: @on_accent; font-weight: 700; }
.calendar .month { font-size: 14px; font-weight: 600; }
"""


def add_months(day, n):
    month = day.month - 1 + n
    year = day.year + month // 12
    month = month % 12 + 1
    return day.replace(year=year, month=month, day=min(day.day, calendar.monthrange(year, month)[1]))


class CalendarPanel(Panel):
    def __init__(self):
        super().__init__("calendar", align="center", css=CSS)
        self.today = dt.date.today()
        self.selected = self.today

        head = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.weekday = label(cls="sub")
        self.date = label(cls="big")
        head.pack_start(self.weekday, False, False, 0)
        head.pack_start(self.date, False, False, 0)
        top = Gtk.Box()
        top.pack_start(head, True, True, 0)
        close = button(label(CLOSE, "icon", xalign=0.5), "round filled", self.close_panel, "Close")
        close.set_valign(Gtk.Align.START)
        top.pack_start(close, False, False, 0)
        self.card.pack_start(top, False, False, 0)
        self.card.pack_start(Gtk.Separator(), False, False, 0)

        nav = Gtk.Box(spacing=4)
        self.month = label(cls="month")
        nav.pack_start(self.month, True, True, 4)
        nav.pack_start(button(CHEV_L, "round icon", lambda: self.move(months=-1), "Previous month"), False, False, 0)
        nav.pack_start(button("Today", "filled", lambda: self.select(self.today)), False, False, 0)
        nav.pack_start(button(CHEV_R, "round icon", lambda: self.move(months=1), "Next month"), False, False, 0)
        self.card.pack_start(nav, False, False, 0)

        self.grid = Gtk.Grid(column_homogeneous=True, row_spacing=2, column_spacing=2)
        self.grid.set_margin_top(8)
        for col, name in enumerate(calendar.day_abbr):  # Monday first
            self.grid.attach(label(name[:2], "weekday", xalign=0.5), col, 0, 1, 1)
        self.days = []
        for row in range(6):
            for col in range(7):
                b = button("", "day")
                b.set_halign(Gtk.Align.CENTER)
                b.connect("clicked", self.on_day)
                self.grid.attach(b, col, row + 1, 1, 1)
                self.days.append(b)
        grid_events = Gtk.EventBox()
        grid_events.add(self.grid)
        grid_events.add_events(Gdk.EventMask.SCROLL_MASK | Gdk.EventMask.SMOOTH_SCROLL_MASK)
        grid_events.connect("scroll-event", self.on_scroll)
        self.card.pack_start(grid_events, False, False, 0)

        self.card.pack_start(Gtk.Separator(), False, False, 0)
        self.info = label(cls="sub")
        self.card.pack_start(self.info, False, False, 0)

        # roll over at midnight if left open
        GLib.timeout_add_seconds(60, self.tick)

    def on_shown(self):
        self.render()

    def tick(self):
        if dt.date.today() != self.today:
            self.today = dt.date.today()
            self.render()
        return True

    def select(self, day):
        self.selected = day
        self.render()

    def move(self, days=0, months=0):
        self.select(add_months(self.selected, months) + dt.timedelta(days=days))

    def on_day(self, b):
        self.select(b.day)

    def on_scroll(self, _w, event):
        direction = event.direction
        if direction == Gdk.ScrollDirection.SMOOTH:
            dy = event.get_scroll_deltas()[2]
            if abs(dy) < 0.5:
                return True
            direction = Gdk.ScrollDirection.DOWN if dy > 0 else Gdk.ScrollDirection.UP
        self.move(months=1 if direction == Gdk.ScrollDirection.DOWN else -1)
        return True

    def on_key(self, event):
        k = event.keyval
        steps = {Gdk.KEY_Left: (-1, 0), Gdk.KEY_Right: (1, 0), Gdk.KEY_Up: (-7, 0), Gdk.KEY_Down: (7, 0),
                 Gdk.KEY_Page_Up: (0, -1), Gdk.KEY_Page_Down: (0, 1)}
        if k in steps:
            self.move(*steps[k])
            return True
        if k in (Gdk.KEY_t, Gdk.KEY_T, Gdk.KEY_Home):
            self.select(self.today)
            return True
        return False

    def render(self):
        s, t = self.selected, self.today
        self.weekday.set_text(t.strftime("%A"))
        self.date.set_text(f"{t.day} {t:%B %Y}")
        self.month.set_text(f"{s:%B %Y}")

        first = s.replace(day=1)
        start = first - dt.timedelta(days=first.weekday())
        for i, b in enumerate(self.days):
            day = start + dt.timedelta(days=i)
            b.day = day
            b.get_child().set_text(str(day.day))
            css_class(b, "other", day.month != s.month)
            css_class(b, "today", day == t)
            css_class(b, "selected", day == s and day != t)
            b.set_visible(i < 35 or (start + dt.timedelta(days=35)).month == s.month)

        delta = (s - t).days
        when = {0: "Today", 1: "Tomorrow", -1: "Yesterday"}.get(
            delta, f"in {delta} days" if delta > 0 else f"{-delta} days ago")
        self.info.set_text(f"{s:%A} {s.day} {s:%B %Y}  ·  {when}  ·  Week {s.isocalendar()[1]}")


if __name__ == "__main__":
    if not claim("calendar"):
        sys.exit(0)
    CalendarPanel().run()
