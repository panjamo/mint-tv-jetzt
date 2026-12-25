# tv-jetzt

- `tv-jetzt.py`: Seite mit dem laufenden Programm der öffentlich-rechtlichen Sender (Menü „TV jetzt“). Klick auf ▶ spielt den Sender in Hypnotix
- `hypnotix-favoriten [SENDER]`: startet Hypnotix gleich in den Favoriten oder mit einem Sender, auch über `hypnotix://`-Links

Programmdaten: epgshare01.online, höchstens alle 6 Stunden. Benennt ein Hypnotix-Update `navigate_to` oder `show_favorites`
um, muss `hypnotix-favoriten.py` angepasst werden.

## Einrichten

```
./install.sh --pruefen   # zeigt nur, was fehlt
./install.sh             # richtet ein, fragt vor sudo und vor dem Einschalten von Timern
```

Beliebig oft ausführbar. Vorhandene andere Dateien werden als `.vorher` beiseitegelegt. Passwörter und Schlüssel
sind nie im Repo; was von Hand nötig ist, steht am Ende der Ausgabe. `einrichten.sh` enthält die gemeinsamen
Funktionen und ist in allen Repos gleich.

## Aufbau

- `bin/` → `~/.local/bin/`
- `desktop/` → `~/.local/share/applications/` (Vorlagen); `hypnotix.desktop` überdeckt den Menüeintrag des Pakets

Änderungen immer hier machen, nicht die Verknüpfungen ersetzen (z. B. mit `sed -i`). Sie wirken sofort.
`.desktop`-Dateien sind Vorlagen (`@HOME@`): nach Änderungen `./install.sh` ausführen.

## Geschichte

Entstanden mit Claude Code. Die Commits vor dem 25.12.2026 sind nachträglich aus alten Sessions wiederhergestellt; Zwischenstände innerhalb weniger Minuten sind zusammengefasst.
