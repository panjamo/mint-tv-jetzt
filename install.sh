#!/bin/bash
# Richtet dieses Repo auf dem Rechner ein. --pruefen zeigt nur, was fehlt. Siehe README.md.
set -uo pipefail
REPO="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
. "$REPO/einrichten.sh"
optionen "$@"

pakete hypnotix python3-gi xdg-utils
ordner "$REPO"
if [ "$(xdg-mime query default x-scheme-handler/hypnotix 2>/dev/null)" != hypnotix-sender.desktop ]; then
    offen "hypnotix://-Links öffnen noch nicht Hypnotix"
    [ -n "$PRUEFEN" ] || xdg-mime default hypnotix-sender.desktop x-scheme-handler/hypnotix
fi
von_hand "In Hypnotix die Sender als Favoriten markieren (Namen siehe Liste oben in tv-jetzt.py)"
fertig
