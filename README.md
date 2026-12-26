# mint-tv-jetzt

Zeigt im Browser, was gerade auf den öffentlich-rechtlichen Sendern läuft. Ein Klick auf ▶ öffnet den Sender in Hypnotix.

## Bestandteile

| Datei | Zweck |
|---|---|
| `bin/tv-jetzt.py` | baut die Programmseite und öffnet sie, im Menü als „TV jetzt“ |
| `bin/hypnotix-favoriten` | startet Hypnotix gleich in den Favoriten, mit Sendername oder `hypnotix://`-Link sofort im Sender; läuft es schon, wird nur umgeschaltet (D-Bus-Aktion `sender`) |
| `bin/hypnotix-favoriten.py` | der eigentliche Starter; Hypnotix selbst bleibt unverändert |

Die Programmdaten kommen von epgshare01.online und werden höchstens alle 6 Stunden geladen. Kein Hintergrunddienst.

## Einrichten

Für Linux Mint / Ubuntu. Als normaler Benutzer, ohne sudo:

```bash
git clone https://github.com/panjamo/mint-tv-jetzt.git
cd mint-tv-jetzt
./install.sh --pruefen   # zeigt nur, was fehlt
./install.sh             # richtet ein
```

Das Skript fragt, bevor es Pakete installiert, und lässt sich beliebig oft ausführen. Vorhandene andere Dateien
legt es als `.vorher` beiseite. Was von Hand zu tun bleibt, steht am Ende der Ausgabe.

Die Seite zeigt nur die Sender, die in Hypnotix Favoriten sind, in derselben Reihenfolge (gelesen aus `~/.cache/hypnotix/favorites/list`). Fehlt die Datei, erscheinen alle Sender. Ein neuer Favorit erscheint nur, wenn er in der Senderliste oben in `tv-jetzt.py` steht, denn dort ist er dem Sender in den Programmdaten zugeordnet.

## Hypnotix-Einstellung: Pan-Scan

Damit Sendungen mit schwarzen Balken das Bild füllen, steht Pan-Scan in den mpv-Optionen von Hypnotix auf 1
(Einstellungen → mpv-Optionen, oder per Befehl). Das wird nicht von `install.sh` gesetzt:

```bash
gsettings set org.x.hypnotix mpv-options 'hwdec=auto-safe panscan=1.0'
```

Vorhandene Optionen dabei beibehalten, `gsettings get org.x.hypnotix mpv-options` zeigt sie. An den Bildrändern wird
dann etwas abgeschnitten.

## Wenn etwas nicht mehr geht

`hypnotix-favoriten.py` greift in Hypnotix ein (`navigate_to`, `show_favorites`). Benennt ein Update diese Funktionen um, muss es
angepasst werden. Zum Abschalten `~/.local/share/applications/hypnotix.desktop` löschen.

Installiert werden Verknüpfungen in dieses Repo: Den Ordner also behalten und Änderungen hier machen, sie wirken sofort.
Ausnahme sind die Vorlagen in `desktop/` (`@HOME@`), nach deren Änderung `./install.sh` nochmals ausführen.

## Lizenz

[MIT](LICENSE)

---

Entstanden mit [Claude Code](https://claude.com/claude-code). `einrichten.sh` enthält die Funktionen von `install.sh` und ist in allen
meinen Repos gleich.
