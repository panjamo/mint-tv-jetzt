#!/usr/bin/python3
# Startet Hypnotix und öffnet nach dem Laden gleich die Favoriten
# (statt der Startseite mit TV/Filme/Serien). Hypnotix selbst bleibt unverändert.
import sys
sys.path.insert(0, "/usr/lib/hypnotix")
sys.argv[0] = "/usr/lib/hypnotix/hypnotix.py"

import hypnotix
from gi.repository import Gio, GLib

_navigate_to = hypnotix.MainWindow.navigate_to
_erster_start = [True]

def navigate_to(self, page, *args, **kwargs):
    _navigate_to(self, page, *args, **kwargs)
    if page == "landing_page" and _erster_start[0]:
        _erster_start[0] = False
        if self.favorite_data:
            GLib.idle_add(lambda: (self.show_favorites(), False)[1])

hypnotix.MainWindow.navigate_to = navigate_to

app = hypnotix.MyApplication("org.x.hypnotix", Gio.ApplicationFlags.FLAGS_NONE)
app.run()
