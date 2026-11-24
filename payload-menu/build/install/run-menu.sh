#!/bin/sh
# run-menu.sh — start the payload menu agent after the exploit gave root.
# Copy the whole install/ tree to the FAT32 exploit stick; the exploit payload
# runs:   sh /media/<stick>/run-menu.sh
# (or from a root shell:  setsid /media/<stick>/bin/nac_menu_agent & )
D=/media/nac-menu
[ -d "$D" ] || D="$(dirname "$0")"
mkdir -p /run/nac-menu
cp -r "$D/etc/nac-payloads" /etc/ 2>/dev/null
cp -r "$D/etc/nac-menu" /etc/ 2>/dev/null
cp "$D/etc/nac-menu-agent.conf" /etc/ 2>/dev/null
setsid "$D/bin/nac_menu_agent" >>/run/nac-menu/agent.log 2>&1 &
echo "nac_menu_agent started (pid $!), ws://127.0.0.1:8765"
# point the NAC browser channel at the menu:
printf 'seturl %s\n' "$(cat "$D/url_psa.txt" 2>/dev/null || cat "$(dirname "$0")/../build/url_psa.txt" 2>/dev/null)" | nc -w 3 127.0.0.1 8766
echo "URL_PSA set — open Connected Apps / reboot browser page to see the menu"
