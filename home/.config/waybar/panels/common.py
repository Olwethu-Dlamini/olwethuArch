"""Shared bits for the bar's drop-down panels (calendar, quick settings, power confirm).

Each panel is a transparent full-screen layer-shell window with one card on it: clicking the
transparent part or pressing Esc closes it, so it behaves like a menu. Only one panel is open at a
time: starting a panel closes any other, and starting the open one again just closes it (toggle).
"""
import os
import signal
import subprocess
import threading

import gi

gi.require_version("Gdk", "3.0")
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
from gi.repository import Gdk, GLib, Gtk, GtkLayerShell, Pango  # noqa: E402

HERE = os.path.dirname(os.path.realpath(__file__))
RUNTIME = os.environ.get("XDG_RUNTIME_DIR", "/tmp")
BAR_HEIGHT = 30  # keep in step with "height" in waybar/config.jsonc


def glyph(cp):
    """Nerd Font glyph from its code point, so the sources stay plain ASCII."""
    return chr(cp)


def sh(*cmd, timeout=10):
    """Run a command, return stdout ('' on any failure). Never raises."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout
    except (OSError, subprocess.SubprocessError):
        return ""


def sh_ok(*cmd, timeout=30):
    """Run a command, return (succeeded, combined output)."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode == 0, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.SubprocessError) as e:
        return False, str(e)


def spawn(*cmd):
    """Start a program detached from the panel, which is about to exit."""
    subprocess.Popen(cmd, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def background(work, done=None):
    """Run work() on a thread and hand its result to done() on the GTK main loop."""
    def run():
        result = work()
        if done:
            GLib.idle_add(lambda: done(result) and False)
    threading.Thread(target=run, daemon=True).start()


def _pid_alive(pid, name):
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as f:
            return name.encode() in f.read()
    except OSError:
        return False


def claim(name, toggle=True):
    """Make this panel the only open one. With toggle, returns False when it was already open (it is
    now closed); without, it always takes over (a new power action replaces the open confirm card)."""
    already_open = False
    for entry in os.listdir(RUNTIME):
        if not (entry.startswith("waybar-panel-") and entry.endswith(".pid")):
            continue
        other = entry[len("waybar-panel-"):-len(".pid")]
        path = os.path.join(RUNTIME, entry)
        try:
            pid = int(open(path).read())
        except (OSError, ValueError):
            continue
        if pid != os.getpid() and _pid_alive(pid, other):
            os.kill(pid, signal.SIGTERM)
            already_open |= other == name
    if already_open and toggle:
        return False
    with open(os.path.join(RUNTIME, f"waybar-panel-{name}.pid"), "w") as f:
        f.write(str(os.getpid()))
    return True


def _load_css(extra):
    with open(os.path.join(HERE, "..", "colors.css")) as f:
        css = f.read()
    with open(os.path.join(HERE, "panels.css")) as f:
        css += f.read()
    provider = Gtk.CssProvider()
    provider.load_from_data((css + extra).encode())
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_USER)


class Panel(Gtk.Window):
    """A card dropped under the bar at `align` ('start', 'center', 'end'), or centred on screen."""

    def __init__(self, name, align="center", centered=False, css=""):
        super().__init__()
        self.name = name
        _load_css(css)
        visual = self.get_screen().get_rgba_visual()
        if visual:
            self.set_visual(visual)
        self.set_app_paintable(True)

        GtkLayerShell.init_for_window(self)
        GtkLayerShell.set_namespace(self, f"waybar-panel-{name}")
        GtkLayerShell.set_layer(self, GtkLayerShell.Layer.OVERLAY)
        for edge in (GtkLayerShell.Edge.TOP, GtkLayerShell.Edge.BOTTOM,
                     GtkLayerShell.Edge.LEFT, GtkLayerShell.Edge.RIGHT):
            GtkLayerShell.set_anchor(self, edge, True)
        GtkLayerShell.set_exclusive_zone(self, -1)  # cover the bar too, so a click on it closes us
        GtkLayerShell.set_keyboard_mode(self, GtkLayerShell.KeyboardMode.EXCLUSIVE)

        # clicks inside the card stop at this box; clicks anywhere else reach the window and close it
        self.card_box = Gtk.EventBox()
        self.card_box.connect("button-press-event", lambda *_: True)
        self.card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.card.get_style_context().add_class("card")
        self.card.get_style_context().add_class(name)
        self.card_box.add(self.card)
        if centered:
            self.card_box.set_halign(Gtk.Align.CENTER)
            self.card_box.set_valign(Gtk.Align.CENTER)
        else:
            self.card_box.set_halign({"start": Gtk.Align.START, "end": Gtk.Align.END}.get(align, Gtk.Align.CENTER))
            self.card_box.set_valign(Gtk.Align.START)
            self.card_box.set_margin_top(BAR_HEIGHT + 6)
            self.card_box.set_margin_start(8)
            self.card_box.set_margin_end(8)
        self.add(self.card_box)

        self.connect("button-press-event", lambda *_: self.close_panel())
        self.connect("key-press-event", self._on_key)
        # claim() in another panel sends SIGTERM: vanish at once. PyGObject runs Python signal
        # handlers inside Gtk.main(); GLib.unix_signal_add swallowed the first SIGTERM here.
        signal.signal(signal.SIGTERM, lambda *_: self.close_panel())

    def _on_key(self, _w, event):
        if event.keyval == Gdk.KEY_Escape:
            if not self.on_escape():
                self.close_panel()
            return True
        return self.on_key(event)

    def on_key(self, event):
        return False

    def on_escape(self):
        """Return True to keep the panel open (e.g. step back from a sub-page)."""
        return False

    def on_shown(self):
        """Runs after show_all(), for widgets that must start hidden."""

    def close_panel(self, *_):
        """Exit straight away: GTK teardown can hang on its image-loader threads, and worker threads
        may still be inside a slow nmcli/bluetoothctl call. Only the pid file needs cleaning up."""
        path = os.path.join(RUNTIME, f"waybar-panel-{self.name}.pid")
        try:
            if int(open(path).read()) == os.getpid():
                os.remove(path)
        except (OSError, ValueError):
            pass
        os._exit(0)

    def run(self):
        self.show_all()
        self.on_shown()
        Gtk.main()


def label(text="", cls=None, xalign=0.0, ellipsize=False, markup=False):
    w = Gtk.Label()
    if markup:
        w.set_markup(text)
    else:
        w.set_text(text)
    w.set_xalign(xalign)
    if ellipsize:
        w.set_ellipsize(Pango.EllipsizeMode.END)
    for c in (cls or "").split():
        w.get_style_context().add_class(c)
    return w


def button(child, cls=None, on_click=None, tooltip=None):
    b = Gtk.Button()
    b.set_relief(Gtk.ReliefStyle.NONE)
    if isinstance(child, str):
        child = label(child, xalign=0.5)
    b.add(child)
    for c in (cls or "").split():
        b.get_style_context().add_class(c)
    if on_click:
        b.connect("clicked", lambda *_: on_click())
    if tooltip:
        b.set_tooltip_text(tooltip)
    return b


def css_class(widget, name, on):
    ctx = widget.get_style_context()
    (ctx.add_class if on else ctx.remove_class)(name)
