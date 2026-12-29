#!/usr/bin/env python3
"""Quick Settings: one panel for Wi-Fi, Bluetooth, sound, brightness, power mode and Do Not Disturb.

Modelled on macOS Control Center / GNOME Quick Settings. The main page has toggle tiles and
sliders; the arrow on a tile opens its page (networks, devices, outputs). Everything goes through
the usual tools: nmcli, bluetoothctl, wpctl/pactl, brightnessctl, makoctl, playerctl, and
power-profiles-daemon over D-Bus (powerprofilesctl costs 0.3 s of CPU per call, too slow to poll).
Optional argument: wifi | bluetooth | sound opens that page directly.
"""
import json
import os
import sys
import time

sys.dont_write_bytecode = True  # keep ~/.config free of __pycache__
from common import (GLib, Gtk, HERE, Panel, background, button, claim, css_class,  # noqa: E402
                    glyph, label, sh, sh_ok, spawn)
from gi.repository import Gio  # noqa: E402

G = {k: glyph(v) for k, v in {
    "wifi0": 0xF092F, "wifi1": 0xF091F, "wifi2": 0xF0922, "wifi3": 0xF0925, "wifi4": 0xF0928,
    "wifi_off": 0xF05AA, "ethernet": 0xF0200, "lock": 0xF033E, "padlock": 0xF0341,
    "bt": 0xF00AF, "bt_on": 0xF00B1, "bt_off": 0xF00B2,
    "vol0": 0xF057F, "vol1": 0xF0580, "vol2": 0xF057E, "mute": 0xF075F,
    "bright": 0xF00DF, "power": 0xF0425, "chev_l": 0xF0141, "chev_r": 0xF0142, "check": 0xF012C,
    "close": 0xF0156, "night": 0xF0594,
    "balanced": 0xF05D1, "power-saver": 0xF032A, "performance": 0xF04C5,
    "bell": 0xF009A, "bell_off": 0xF009B, "headphones": 0xF02CB, "speaker": 0xF04C3, "mic": 0xF036C,
    "phone": 0xF011C, "keyboard": 0xF030C, "mouse": 0xF037D, "prev": 0xF04AE, "play": 0xF040A,
    "pause": 0xF03E4, "next": 0xF04AD,
    "bat0": 0xF007A, "bat1": 0xF007C, "bat2": 0xF007E, "bat3": 0xF0080, "bat4": 0xF0079, "charging": 0xF0084,
}.items()}

PROFILE_NAMES = {"power-saver": "Power Saver", "balanced": "Balanced", "performance": "Performance"}
SINK = "@DEFAULT_AUDIO_SINK@"
BATTERY = "/sys/class/power_supply/BAT0"
NIGHTLIGHT = os.path.join(HERE, "nightlight.sh")

CSS = """
.quick { min-width: 360px; }
.quick .tile { background: @tile; border-radius: 14px; }
.quick .tile button { border-radius: 14px; padding: 10px 12px; }
.quick .tile button.chev { padding: 10px 10px; border-top-left-radius: 0; border-bottom-left-radius: 0; }
.quick .tile button:hover { background: alpha(#ffffff, 0.06); }
.quick .tile .icon { color: @muted; font-size: 18px; }
.quick .tile.on { background: @accent; }
.quick .tile.on label, .quick .tile.on .icon { color: @on_accent; }
.quick .tile.on .sub { color: alpha(@on_accent, 0.78); }
.quick .tile.pale .icon { color: @faint; }
.quick .divider { background: alpha(#000000, 0.18); min-width: 1px; margin: 10px 0; }
.quick .slider-icon { font-size: 18px; color: @fg; min-width: 28px; }
.quick .slider-value { color: @muted; font-size: 12px; font-feature-settings: "tnum"; }
.quick .slider-value.boost { color: @accent_hi; font-weight: 600; }
.quick scale marks, .quick scale mark indicator { color: @muted; min-height: 4px; min-width: 1px; }
.quick .media { background: @tile; border-radius: 14px; padding: 10px 12px; }
.quick .battery { font-size: 18px; }
.quick .battery.critical { color: @critical; }
.quick .status { color: @muted; font-size: 12px; margin: 6px 4px 0 4px; }
.quick .status.error { color: @critical; }
"""


# ---------- reading state (runs on worker threads) ----------

def terse(line):
    """Split one nmcli -t line on ':' while honouring its '\\:' escapes."""
    out, cur, esc = [], "", False
    for ch in line:
        if esc:
            cur += ch
            esc = False
        elif ch == "\\":
            esc = True
        elif ch == ":":
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


def wifi_icon(signal):
    return G[f"wifi{min(4, max(0, (signal + 19) // 20))}"]


def read_wifi(rescan="no"):
    on = sh("nmcli", "radio", "wifi").strip() == "enabled"
    nets = {}
    if on:
        out = sh("nmcli", "-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "dev", "wifi", "list", "--rescan", rescan,
                 timeout=20)
        for line in out.splitlines():
            in_use, ssid, signal, security = (terse(line) + ["", "", "0", ""])[:4]
            if not ssid:
                continue
            signal = int(signal or 0)
            prev = nets.get(ssid)
            if prev is None or in_use == "*" or (signal > prev["signal"] and not prev["active"]):
                nets[ssid] = {"ssid": ssid, "signal": signal, "secure": security not in ("", "--"),
                              "active": in_use == "*" or bool(prev and prev["active"])}
    active = next((n for n in nets.values() if n["active"]), None)
    wired = any(terse(line)[1:3] == ["ethernet", "connected"]
                for line in sh("nmcli", "-t", "-f", "DEVICE,TYPE,STATE", "dev").splitlines())
    return {"on": on, "active": active, "wired": wired,
            "networks": sorted(nets.values(), key=lambda n: (not n["active"], -n["signal"]))}


def read_known_wifi():
    """SSID -> saved connection name, so known networks connect without asking for the password."""
    known = {}
    for line in sh("nmcli", "-t", "-f", "NAME,TYPE", "con", "show").splitlines():
        name, kind = (terse(line) + [""])[:2]
        if kind == "802-11-wireless":
            ssid = terse(sh("nmcli", "-g", "802-11-wireless.ssid", "con", "show", "id", name).strip())[0]
            known[ssid or name] = name
    return known


def read_bluetooth():
    show = sh("bluetoothctl", "show")
    if "Controller" not in show:
        return {"present": False, "on": False, "devices": []}
    on = "Powered: yes" in show
    devices = []
    if on:
        for line in sh("bluetoothctl", "devices", "Paired").splitlines():
            parts = line.split(" ", 2)
            if len(parts) < 3 or parts[0] != "Device":
                continue
            info = sh("bluetoothctl", "info", parts[1])
            battery = None
            for row in info.splitlines():
                if "Battery Percentage" in row and "(" in row:
                    battery = row.rsplit("(", 1)[1].rstrip(")")
            icon = next((r.split(":", 1)[1].strip() for r in info.splitlines() if r.strip().startswith("Icon:")), "")
            devices.append({"mac": parts[1], "name": parts[2], "icon": icon, "battery": battery,
                            "connected": "Connected: yes" in info})
    devices.sort(key=lambda d: (not d["connected"], d["name"].lower()))
    return {"present": True, "on": on, "devices": devices}


def read_volume():
    out = sh("wpctl", "get-volume", SINK)  # "Volume: 0.45 [MUTED]"
    try:
        vol = round(float(out.split()[1]) * 100)
    except (IndexError, ValueError):
        vol = 0
    return {"volume": vol, "muted": "MUTED" in out}


def read_devices(kind):
    """Audio outputs ('sinks') or inputs ('sources') plus which one is the default."""
    try:
        items = json.loads(sh("pactl", "-f", "json", "list", kind) or "[]")
    except json.JSONDecodeError:
        items = []
    default = sh("pactl", f"get-default-{kind[:-1]}").strip()
    return [{"name": d["name"], "label": d.get("description") or d["name"], "default": d["name"] == default}
            for d in items if not d["name"].endswith(".monitor")]


def read_brightness():
    parts = sh("brightnessctl", "-m").strip().split(",")
    try:
        return int(parts[3].rstrip("%"))
    except (IndexError, ValueError):
        return None


PPD = "org.freedesktop.UPower.PowerProfiles"


def ppd():
    return Gio.DBusProxy.new_for_bus_sync(Gio.BusType.SYSTEM, Gio.DBusProxyFlags.NONE, None, PPD,
                                          "/org/freedesktop/UPower/PowerProfiles", PPD, None)


def read_profiles():
    try:
        proxy = ppd()
        current = proxy.get_cached_property("ActiveProfile").unpack()
        profiles = [p["Profile"] for p in proxy.get_cached_property("Profiles").unpack()]
    except (GLib.Error, AttributeError):  # daemon not running: the properties are missing
        return {"current": "", "all": []}
    return {"current": current, "all": profiles}


def set_profile(name):
    try:
        ppd().call_sync("org.freedesktop.DBus.Properties.Set",
                        GLib.Variant("(ssv)", (PPD, "ActiveProfile", GLib.Variant("s", name))),
                        Gio.DBusCallFlags.NONE, 2000, None)
    except GLib.Error:
        pass


def read_battery():
    try:
        cap = int(open(f"{BATTERY}/capacity").read())
        status = open(f"{BATTERY}/status").read().strip()
        capped = "[Long_Life]" in open(f"{BATTERY}/charge_types").read()
    except OSError:
        return None
    return {"capacity": cap, "status": status, "capped": capped}


def read_media():
    status = sh("playerctl", "status", timeout=2).strip()
    if status not in ("Playing", "Paused"):
        return None
    meta = sh("playerctl", "metadata", "--format", "{{title}}\t{{artist}}", timeout=2).rstrip("\n").split("\t")
    return {"playing": status == "Playing", "title": meta[0] or "Unknown", "artist": meta[1] if len(meta) > 1 else ""}


def read_main():
    return {"wifi": read_wifi(), "bt": read_bluetooth(), "volume": read_volume(), "brightness": read_brightness(),
            "profiles": read_profiles(), "dnd": "do-not-disturb" in sh("makoctl", "mode"),
            "night": sh(NIGHTLIGHT, "status").strip() == "on",
            "battery": read_battery(), "media": read_media()}


# ---------- widgets ----------

class Tile(Gtk.Box):
    """A rounded toggle with icon, title and subtitle, plus an optional arrow that opens a page."""

    def __init__(self, title, on_toggle, on_open=None):
        super().__init__()
        css_class(self, "tile", True)
        inner = Gtk.Box(spacing=10)
        self.icon = label("", "icon", xalign=0.5)
        self.icon.set_size_request(22, -1)
        text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.title = label(title, ellipsize=True)
        self.title.get_style_context().add_class("tile-title")
        self.sub = label("", "sub", ellipsize=True)
        text.pack_start(self.title, False, False, 0)
        text.pack_start(self.sub, False, False, 0)
        inner.pack_start(self.icon, False, False, 0)
        inner.pack_start(text, True, True, 0)
        self.main = button(inner, on_click=on_toggle)
        self.pack_start(self.main, True, True, 0)
        if on_open:
            divider = Gtk.Box()
            divider.get_style_context().add_class("divider")
            self.pack_start(divider, False, False, 0)
            self.pack_start(button(label(G["chev_r"], "icon", xalign=0.5), "chev", on_open), False, False, 0)

    def set(self, icon, sub, on, pale=False):
        self.icon.set_text(icon)
        self.sub.set_text(sub)
        css_class(self, "on", on)
        css_class(self, "pale", pale)


def row(icon, title, sub="", trailing="", on_click=None, active=False):
    box = Gtk.Box(spacing=10)
    box.pack_start(label(icon, "icon", xalign=0.5), False, False, 0)
    text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    text.pack_start(label(title, ellipsize=True), False, False, 0)
    if sub:
        text.pack_start(label(sub, "sub", ellipsize=True), False, False, 0)
    box.pack_start(text, True, True, 0)
    if trailing:
        box.pack_start(label(trailing, "check" if trailing == G["check"] else "icon faint"), False, False, 0)
    b = button(box, "row", on_click)
    css_class(b, "active", active)
    return b


class Slider(Gtk.Box):
    """Icon button + slider + value. Drags are sent at most every 40 ms and outside updates are
    ignored meanwhile. `mark` draws a tick (100% on the volume slider, where boost starts)."""

    def __init__(self, on_icon, on_change, minimum=0, maximum=100, mark=None):
        super().__init__(spacing=6)
        self.icon = button(label("", "slider-icon", xalign=0.5), "round", on_icon)
        self.scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, minimum, maximum, 1)
        self.scale.set_draw_value(False)
        if mark is not None:
            self.scale.add_mark(mark, Gtk.PositionType.BOTTOM, None)
        self.mark = mark
        self.scale.connect("value-changed", self._changed)
        self.value = label("", "slider-value", xalign=1.0)
        self.value.set_width_chars(5)
        self.on_change = on_change
        self.pending = None
        self.touched = 0.0
        self.quiet = False
        self.pack_start(self.icon, False, False, 0)
        self.pack_start(self.scale, True, True, 0)
        self.pack_start(self.value, False, False, 0)

    def _show_value(self, value):
        self.value.set_text(f"{value}%")
        css_class(self.value, "boost", self.mark is not None and value > self.mark)

    def _changed(self, scale):
        self._show_value(int(scale.get_value()))
        if self.quiet:
            return
        self.touched = time.monotonic()
        first = self.pending is None
        self.pending = int(scale.get_value())
        if first:
            GLib.timeout_add(40, self._flush)

    def _flush(self):
        value, self.pending = self.pending, None
        background(lambda: self.on_change(value))
        return False

    def set(self, value, icon):
        self.icon.get_child().set_text(icon)
        if value is not None and time.monotonic() - self.touched > 1.5:
            self.quiet = True
            self.scale.set_value(value)
            self.quiet = False
            self._show_value(value)


# ---------- the panel ----------

class QuickSettings(Panel):
    def __init__(self, start_page):
        super().__init__("quick", align="end", css=CSS)
        self.state = None
        self.known = {}
        self.password_for = None

        self.stack = Gtk.Stack()
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.stack.set_transition_duration(160)
        self.stack.set_hhomogeneous(True)
        self.stack.set_vhomogeneous(False)
        self.stack.set_interpolate_size(True)
        self.card.pack_start(self.stack, True, True, 0)

        self.stack.add_named(self.build_main(), "main")
        self.stack.add_named(self.build_wifi(), "wifi")
        self.stack.add_named(self.build_bluetooth(), "bluetooth")
        self.stack.add_named(self.build_sound(), "sound")
        self.start_page = start_page

        self.refresh()
        GLib.timeout_add_seconds(3, self.tick)

    def on_shown(self):
        self.media.hide()
        self.password_box.hide()
        if self.start_page != "main":
            self.open_page(self.start_page)

    def on_escape(self):
        if self.stack.get_visible_child_name() != "main":
            self.stack.set_visible_child_name("main")
            return True
        return False

    def tick(self):
        if self.stack.get_visible_child_name() == "main":
            self.refresh()
        return True

    # --- main page ---

    def build_main(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)

        head = Gtk.Box(spacing=8)
        self.battery_icon = label("", "icon battery")
        self.battery_text = label("", "title")
        self.battery_sub = label("", "sub", ellipsize=True)
        head.pack_start(self.battery_icon, False, False, 2)
        head.pack_start(self.battery_text, False, False, 0)
        head.pack_start(self.battery_sub, True, True, 0)
        head.pack_start(button(label(G["lock"], "icon", xalign=0.5), "round filled", self.lock, "Lock"),
                        False, False, 0)
        head.pack_start(button(label(G["power"], "icon", xalign=0.5), "round filled", self.power_off, "Shut Down…"),
                        False, False, 0)
        head.pack_start(button(label(G["close"], "icon", xalign=0.5), "round filled", self.close_panel, "Close"),
                        False, False, 0)
        page.pack_start(head, False, False, 0)

        grid = Gtk.Grid(column_homogeneous=True, row_spacing=8, column_spacing=8)
        grid.set_margin_top(6)
        self.wifi_tile = Tile("Wi-Fi", self.toggle_wifi, lambda: self.open_page("wifi"))
        self.bt_tile = Tile("Bluetooth", self.toggle_bluetooth, lambda: self.open_page("bluetooth"))
        self.power_tile = Tile("Power Mode", self.cycle_profile)
        self.dnd_tile = Tile("Do Not Disturb", self.toggle_dnd)
        grid.attach(self.wifi_tile, 0, 0, 1, 1)
        grid.attach(self.bt_tile, 1, 0, 1, 1)
        grid.attach(self.power_tile, 0, 1, 1, 1)
        grid.attach(self.dnd_tile, 1, 1, 1, 1)
        self.night_tile = Tile("Night Light", self.toggle_night)
        grid.attach(self.night_tile, 0, 2, 1, 1)
        page.pack_start(grid, False, False, 0)

        sliders = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        sliders.set_margin_top(6)
        vol_row = Gtk.Box(spacing=2)
        # up to 150% like pavucontrol; past the tick at 100% the figure turns purple (boost)
        self.volume = Slider(self.toggle_mute, self.set_volume, maximum=150, mark=100)
        vol_row.pack_start(self.volume, True, True, 0)
        vol_row.pack_start(button(label(G["chev_r"], "icon", xalign=0.5), "round", lambda: self.open_page("sound"),
                                  "Output device"), False, False, 0)
        sliders.pack_start(vol_row, False, False, 0)
        self.brightness = Slider(None, self.set_brightness, minimum=1)
        self.brightness.set_margin_end(36)  # line up with the volume slider, which has an arrow
        sliders.pack_start(self.brightness, False, False, 0)
        page.pack_start(sliders, False, False, 0)

        self.media = Gtk.Box(spacing=8)
        self.media.get_style_context().add_class("media")
        text = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.media_title = label("", ellipsize=True)
        self.media_artist = label("", "sub", ellipsize=True)
        text.pack_start(self.media_title, False, False, 0)
        text.pack_start(self.media_artist, False, False, 0)
        self.media.pack_start(text, True, True, 0)
        self.play_button = button(label(G["play"], "icon", xalign=0.5), "round",
                                  lambda: self.media_cmd("play-pause"))
        for widget in (button(label(G["prev"], "icon", xalign=0.5), "round", lambda: self.media_cmd("previous")),
                       self.play_button,
                       button(label(G["next"], "icon", xalign=0.5), "round", lambda: self.media_cmd("next"))):
            self.media.pack_start(widget, False, False, 0)
        page.pack_start(self.media, False, False, 4)
        return page

    def refresh(self):
        background(read_main, self.show_main)

    def show_main(self, s):
        self.state = s
        w = s["wifi"]
        if not w["on"]:
            self.wifi_tile.set(G["wifi_off"], "Off", False, pale=True)
        elif w["active"]:
            self.wifi_tile.set(wifi_icon(w["active"]["signal"]), w["active"]["ssid"], True)
        elif w["wired"]:
            self.wifi_tile.set(G["ethernet"], "Wired", True)
        else:
            self.wifi_tile.set(G["wifi0"], "Not connected", True)

        b = s["bt"]
        connected = [d for d in b["devices"] if d["connected"]]
        if not b["present"]:
            self.bt_tile.set(G["bt"], "No adapter", False, pale=True)
        elif not b["on"]:
            self.bt_tile.set(G["bt"], "Off", False, pale=True)
        elif connected:
            more = f" +{len(connected) - 1}" if len(connected) > 1 else ""
            self.bt_tile.set(G["bt_on"], connected[0]["name"] + more, True)
        else:
            self.bt_tile.set(G["bt"], "On", True)

        p = s["profiles"]["current"]
        self.power_tile.set(G.get(p, G["balanced"]), PROFILE_NAMES.get(p, p.title() or "Unavailable"),
                            p in ("power-saver", "performance"))
        self.dnd_tile.set(G["bell_off"] if s["dnd"] else G["bell"], "On" if s["dnd"] else "Off", s["dnd"])
        self.night_tile.set(G["night"], "On" if s["night"] else "Off", s["night"], pale=not s["night"])

        v = s["volume"]
        icon = G["mute"] if v["muted"] or v["volume"] == 0 else G[f"vol{min(2, v['volume'] // 34)}"]
        self.volume.set(v["volume"], icon)
        self.brightness.set(s["brightness"], G["bright"])
        self.brightness.set_visible(s["brightness"] is not None)

        bat = s["battery"]
        if bat:
            level = G[f"bat{min(4, bat['capacity'] // 20)}"]
            self.battery_icon.set_text(G["charging"] if bat["status"] == "Charging" else level)
            self.battery_text.set_text(f"{bat['capacity']}%")
            status = {"Not charging": "Plugged in", "Full": "Fully charged"}.get(bat["status"], bat["status"])
            self.battery_sub.set_text(status + ("  ·  held at 60%" if bat["capped"] else ""))
            css_class(self.battery_icon, "critical", bat["capacity"] <= 12 and bat["status"] != "Charging")

        m = s["media"]
        self.media.set_visible(m is not None)
        if m:
            self.media_title.set_text(m["title"])
            self.media_artist.set_text(m["artist"])
            self.play_button.get_child().set_text(G["pause"] if m["playing"] else G["play"])

    def after(self, work, delay=0.6):
        """Run an action, then re-read the state once the system has caught up."""
        def run():
            result = work()
            time.sleep(delay)
            return result
        background(run, lambda _r: self.refresh_current())

    def refresh_current(self):
        page = self.stack.get_visible_child_name()
        if page == "main":
            self.refresh()
        else:
            self.open_page(page, rescan=False)

    def toggle_wifi(self):
        on = self.state and self.state["wifi"]["on"]
        self.after(lambda: sh("nmcli", "radio", "wifi", "off" if on else "on"), delay=1.5)

    def toggle_bluetooth(self):
        on = self.state and self.state["bt"]["on"]
        self.after(lambda: set_bluetooth(not on), delay=0.8)

    def cycle_profile(self):
        p = (self.state or {}).get("profiles") or {"all": [], "current": ""}
        if not p["all"]:
            return
        order = p["all"]
        nxt = order[(order.index(p["current"]) + 1) % len(order)] if p["current"] in order else order[0]
        self.after(lambda: set_profile(nxt), delay=0.2)

    def toggle_dnd(self):
        def work():
            sh("makoctl", "mode", "-t", "do-not-disturb")
            sh("pkill", "-RTMIN+9", "waybar")  # custom/dnd on the bar
        self.after(work, delay=0.1)

    def toggle_night(self):
        self.after(lambda: sh(NIGHTLIGHT, "toggle"), delay=0.3)

    def toggle_mute(self):
        self.after(lambda: sh("wpctl", "set-mute", SINK, "toggle"), delay=0.1)

    def set_volume(self, value):
        if self.state and self.state["volume"]["muted"] and value > 0:
            sh("wpctl", "set-mute", SINK, "0")
            self.state["volume"]["muted"] = False
        sh("wpctl", "set-volume", "-l", "1.5", SINK, f"{value}%")

    @staticmethod
    def set_brightness(value):
        sh("brightnessctl", "-q", "set", f"{max(1, value)}%")

    def media_cmd(self, cmd):
        self.after(lambda: sh("playerctl", cmd), delay=0.4)

    def lock(self):
        spawn(os.path.expanduser("~/.config/sway/lock.sh"))
        self.close_panel()

    def power_off(self):
        spawn(os.path.join(HERE, "power_confirm.py"), "poweroff")  # it closes this panel when it opens

    # --- sub-pages ---

    def page(self, title, on_toggle=None):
        """Header with a back arrow, title and optional switch; a scrolling list; a footer."""
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        head = Gtk.Box(spacing=6)
        head.pack_start(button(label(G["chev_l"], "icon", xalign=0.5), "round filled",
                               lambda: self.stack.set_visible_child_name("main"), "Back"), False, False, 0)
        head.pack_start(label(title, "title"), True, True, 4)
        switch = None
        if on_toggle:
            switch = Gtk.Switch()
            switch.set_valign(Gtk.Align.CENTER)
            switch.connect("notify::active", lambda s, _p: None if getattr(s, "quiet", False) else on_toggle(s.get_active()))
            head.pack_start(switch, False, False, 0)
        head.pack_start(button(label(G["close"], "icon", xalign=0.5), "round filled", self.close_panel, "Close"),
                        False, False, 0)
        page.pack_start(head, False, False, 0)
        page.pack_start(Gtk.Separator(), False, False, 0)

        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroller.set_propagate_natural_height(True)
        scroller.set_max_content_height(330)
        lst = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        scroller.add(lst)
        page.pack_start(scroller, False, False, 0)
        status = label("", "status", ellipsize=True)
        status.set_no_show_all(True)  # only takes space while it has something to say
        page.pack_start(status, False, False, 0)
        return page, lst, switch, status

    @staticmethod
    def set_switch(switch, value):
        switch.quiet = True
        switch.set_active(value)
        switch.quiet = False

    @staticmethod
    def fill(lst, rows, empty):
        for child in lst.get_children():
            child.destroy()
        for r in rows or [label(empty, "sub", xalign=0.5)]:
            lst.pack_start(r, False, False, 0)
        lst.show_all()

    def footer(self, page, text, *cmd):
        page.pack_start(Gtk.Separator(), False, False, 0)
        b = button(label(text), on_click=lambda: (spawn(*cmd), self.close_panel()))
        page.pack_start(b, False, False, 0)

    def say(self, status, text, error=False):
        status.set_text(text)
        status.set_visible(bool(text))
        css_class(status, "error", error)

    def open_page(self, name, rescan=True):
        self.stack.set_visible_child_name(name)
        if name == "wifi":
            if rescan:
                self.say(self.wifi_status, "Searching for networks…")
            background(lambda: (read_wifi("yes" if rescan else "no"), read_known_wifi()), self.show_wifi)
        elif name == "bluetooth":
            background(read_bluetooth, self.show_bluetooth)
        elif name == "sound":
            background(lambda: (read_devices("sinks"), read_devices("sources")), self.show_sound)

    # Wi-Fi page

    def build_wifi(self):
        page, self.wifi_list, self.wifi_switch, self.wifi_status = self.page(
            "Wi-Fi", lambda on: self.after(lambda: sh("nmcli", "radio", "wifi", "on" if on else "off"), delay=2))
        self.password_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.password_label = label("", "sub")
        self.password = Gtk.Entry()
        self.password.set_visibility(False)
        self.password.set_placeholder_text("Password")
        self.password.connect("activate", lambda *_: self.join_with_password())
        actions = Gtk.Box(spacing=6, homogeneous=True)
        actions.pack_start(button("Cancel", "filled", lambda: self.password_box.hide()), True, True, 0)
        actions.pack_start(button("Join", "primary", self.join_with_password), True, True, 0)
        for widget in (self.password_label, self.password, actions):
            self.password_box.pack_start(widget, False, False, 0)
        page.pack_start(self.password_box, False, False, 4)
        self.footer(page, "Network Settings…", "nm-connection-editor")
        return page

    def show_wifi(self, result):
        wifi, self.known = result
        self.set_switch(self.wifi_switch, wifi["on"])
        if self.wifi_status.get_text() == "Searching for networks…":
            self.say(self.wifi_status, "")
        rows = []
        for n in wifi["networks"]:
            sub = "Connected" if n["active"] else ("Saved" if n["ssid"] in self.known else "")
            rows.append(row(wifi_icon(n["signal"]), n["ssid"], sub,
                            G["check"] if n["active"] else (G["padlock"] if n["secure"] else ""),
                            on_click=(lambda n=n: self.join(n)), active=n["active"]))
        self.fill(self.wifi_list, rows, "Wi-Fi is off" if not wifi["on"] else "No networks found")

    def join(self, net):
        if net["active"]:
            return
        if net["ssid"] in self.known:
            self.connect_wifi(net["ssid"], ("nmcli", "con", "up", "id", self.known[net["ssid"]]))
        elif net["secure"]:
            self.password_for = net["ssid"]
            self.password_label.set_text(f"Enter the password for “{net['ssid']}”")
            self.password.set_text("")
            self.password_box.show_all()
            self.password.grab_focus()
        else:
            self.connect_wifi(net["ssid"], ("nmcli", "dev", "wifi", "connect", net["ssid"]))

    def join_with_password(self):
        ssid, pw = self.password_for, self.password.get_text()
        if not ssid or not pw:
            return
        self.password_box.hide()
        self.connect_wifi(ssid, ("nmcli", "dev", "wifi", "connect", ssid, "password", pw), new=True)

    def connect_wifi(self, ssid, cmd, new=False):
        self.say(self.wifi_status, f"Connecting to {ssid}…")

        def wifi_profiles():
            return {uuid for uuid, kind in ((terse(line) + [""])[:2] for line in
                                            sh("nmcli", "-t", "-f", "UUID,TYPE", "con", "show").splitlines())
                    if kind == "802-11-wireless"}

        def work():
            before = wifi_profiles() if new else set()
            ok, out = sh_ok(*cmd, timeout=45)
            if not ok and new:  # a wrong password leaves a half-made profile behind; drop only that one
                for uuid in wifi_profiles() - before:
                    sh("nmcli", "con", "delete", "uuid", uuid)
            return ok, out

        def done(result):
            ok, out = result
            if ok:
                self.say(self.wifi_status, f"Connected to {ssid}")
            else:
                reason = out.splitlines()[-1] if out else "unknown error"
                self.say(self.wifi_status, reason.replace("Error: ", ""), error=True)
            self.open_page("wifi", rescan=False)
        background(work, done)

    # Bluetooth page

    def build_bluetooth(self):
        page, self.bt_list, self.bt_switch, self.bt_status = self.page(
            "Bluetooth", lambda on: self.after(lambda: set_bluetooth(on), delay=0.8))
        self.footer(page, "Bluetooth Settings… (pair new devices)", "blueman-manager")
        return page

    def show_bluetooth(self, bt):
        self.set_switch(self.bt_switch, bt["on"])
        icons = {"audio-headset": G["headphones"], "audio-headphones": G["headphones"], "audio-card": G["speaker"],
                 "phone": G["phone"], "input-keyboard": G["keyboard"], "input-mouse": G["mouse"]}
        rows = []
        for d in bt["devices"]:
            sub = "Connected" if d["connected"] else "Not connected"
            if d["battery"]:
                sub += f"  ·  {d['battery']}%"
            rows.append(row(icons.get(d["icon"], G["bt"]), d["name"], sub, G["check"] if d["connected"] else "",
                            on_click=(lambda d=d: self.toggle_device(d)), active=d["connected"]))
        empty = "Bluetooth is off" if not bt["on"] else ("No Bluetooth adapter" if not bt["present"]
                                                         else "No paired devices yet")
        self.fill(self.bt_list, rows, empty)

    def toggle_device(self, d):
        verb = "disconnect" if d["connected"] else "connect"
        self.say(self.bt_status, f"{'Disconnecting from' if d['connected'] else 'Connecting to'} {d['name']}…")

        def done(result):
            ok, _out = result
            self.say(self.bt_status, "" if ok else f"Could not {verb} {d['name']}", error=not ok)
            self.open_page("bluetooth")
        background(lambda: sh_ok("bluetoothctl", "--timeout", "20", verb, d["mac"], timeout=25), done)

    # Sound page

    def build_sound(self):
        page, self.sound_list, _switch, _status = self.page("Sound")
        # through the desktop entry, which runs it under XWayland so it gets a close button
        self.footer(page, "Sound Settings…", "gtk-launch", "org.pulseaudio.pavucontrol")
        return page

    def show_sound(self, result):
        sinks, sources = result
        rows = [label("OUTPUT", "section")]
        for d in sinks:
            icon = G["headphones"] if any(k in d["name"] for k in ("bluez", "headphone", "headset")) else G["speaker"]
            rows.append(row(icon, d["label"], trailing=G["check"] if d["default"] else "", active=d["default"],
                            on_click=(lambda d=d: self.after(lambda: sh("pactl", "set-default-sink", d["name"])))))
        rows.append(label("INPUT", "section"))
        for d in sources:
            rows.append(row(G["mic"], d["label"], trailing=G["check"] if d["default"] else "", active=d["default"],
                            on_click=(lambda d=d: self.after(lambda: sh("pactl", "set-default-source", d["name"])))))
        self.fill(self.sound_list, rows, "")


def set_bluetooth(on):
    if on:
        sh("rfkill", "unblock", "bluetooth")
        time.sleep(0.3)
    sh("bluetoothctl", "power", "on" if on else "off")


if __name__ == "__main__":
    start = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] in ("wifi", "bluetooth", "sound") else "main"
    if claim("quick"):
        QuickSettings(start).run()
