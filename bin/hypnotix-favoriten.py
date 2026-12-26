#!/usr/bin/python3
# Startet Hypnotix und öffnet nach dem Laden gleich die Favoriten
# (statt der Startseite mit TV/Filme/Serien). Hypnotix selbst bleibt unverändert.
# Optional: Sendername oder hypnotix://<Name> als Argument -> dieser Favorit wird abgespielt.
import sys
from urllib.parse import unquote

fern = len(sys.argv) > 1 and sys.argv[1] == "--fern"
if fern:
    del sys.argv[1]
sender = None
if len(sys.argv) > 1 and sys.argv[1].strip():
    sender = sys.argv[1]
    if sender.startswith("hypnotix:"):
        sender = unquote(sender[len("hypnotix:"):].lstrip("/")).rstrip("/")
del sys.argv[1:]

from gi.repository import Gio, GLib

if fern:
    # Sender an ein laufendes Hypnotix (über diesen Starter gestartet) schicken.
    # Exit 0 = erledigt, 1 = keine passende Instanz.
    try:
        Gio.bus_get_sync(Gio.BusType.SESSION).call_sync(
            "org.x.hypnotix", "/org/x/hypnotix", "org.freedesktop.Application",
            "ActivateAction", GLib.Variant("(sava{sv})", ("sender", [GLib.Variant("s", sender)], {})),
            None, Gio.DBusCallFlags.NONE, 3000, None)
        sys.exit(0)
    except GLib.Error:
        sys.exit(1)

sys.path.insert(0, "/usr/lib/hypnotix")
sys.argv[0] = "/usr/lib/hypnotix/hypnotix.py"

import hypnotix


def norm(name):
    return (name or "").replace("Ⓖ", "").strip().casefold()


_navigate_to = hypnotix.MainWindow.navigate_to
_erster_start = [True]
_fenster = []


def abspielen(self, channel, versuche=50):
    """Erst abspielen, wenn Hypnotix seinen Player angelegt hat. Sonst legen
    beim Start play_async und der realize-Handler gleichzeitig je einen
    mpv-Player an, und der verwaiste spielt im Hintergrund weiter."""
    if self.mpv is None and versuche > 0:
        self.channel_stack.set_visible_child_name("channel_page")
        GLib.timeout_add(100, abspielen, self, channel, versuche - 1)
    else:
        self.play_async(channel)
    return False


def favoriten_zeigen(self, sender=None):
    self.show_favorites()
    if sender:
        for row in self.channels_listbox.get_children():
            if norm(row.channel.name) == norm(sender):
                self.channels_listbox.select_row(row)
                self.active_channel = row.channel
                abspielen(self, row.channel)
                break
        else:
            print(f"Sender nicht in den Favoriten: {sender}")
    return False


def navigate_to(self, page, *args, **kwargs):
    if not _fenster:
        _fenster.append(self)
    _navigate_to(self, page, *args, **kwargs)
    if page == "landing_page" and _erster_start[0]:
        _erster_start[0] = False
        if self.favorite_data:
            GLib.idle_add(favoriten_zeigen, self, sender)


hypnotix.MainWindow.navigate_to = navigate_to

def sender_aktion(_aktion, wert):
    if _fenster:
        fenster = _fenster[0]
        fenster.window.present()
        GLib.idle_add(favoriten_zeigen, fenster, wert.get_string())


app = hypnotix.MyApplication("org.x.hypnotix", Gio.ApplicationFlags.FLAGS_NONE)
aktion = Gio.SimpleAction.new("sender", GLib.VariantType.new("s"))
aktion.connect("activate", sender_aktion)
app.add_action(aktion)
app.run()
