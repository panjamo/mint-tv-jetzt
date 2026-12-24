#!/usr/bin/python3
# Startet Hypnotix und öffnet nach dem Laden gleich die Favoriten
# (statt der Startseite mit TV/Filme/Serien). Hypnotix selbst bleibt unverändert.
# Optional: Sendername oder hypnotix://<Name> als Argument -> dieser Favorit wird abgespielt.
import sys
from urllib.parse import unquote

sender = None
if len(sys.argv) > 1 and sys.argv[1].strip():
    sender = sys.argv[1]
    if sender.startswith("hypnotix:"):
        sender = unquote(sender[len("hypnotix:"):].lstrip("/")).rstrip("/")
del sys.argv[1:]

sys.path.insert(0, "/usr/lib/hypnotix")
sys.argv[0] = "/usr/lib/hypnotix/hypnotix.py"

import hypnotix
from gi.repository import Gio, GLib


def norm(name):
    return (name or "").replace("Ⓖ", "").strip().casefold()


_navigate_to = hypnotix.MainWindow.navigate_to
_erster_start = [True]


def favoriten_zeigen(self):
    self.show_favorites()
    if sender:
        for row in self.channels_listbox.get_children():
            if norm(row.channel.name) == norm(sender):
                self.channels_listbox.select_row(row)
                self.active_channel = row.channel
                self.play_async(row.channel)
                break
        else:
            print(f"Sender nicht in den Favoriten: {sender}")
    return False


def navigate_to(self, page, *args, **kwargs):
    _navigate_to(self, page, *args, **kwargs)
    if page == "landing_page" and _erster_start[0]:
        _erster_start[0] = False
        if self.favorite_data:
            GLib.idle_add(favoriten_zeigen, self)


hypnotix.MainWindow.navigate_to = navigate_to

app = hypnotix.MyApplication("org.x.hypnotix", Gio.ApplicationFlags.FLAGS_NONE)
app.run()
