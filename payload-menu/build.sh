#!/bin/sh
# build.sh — build the NAC payload-menu agent (ARM32) and assemble the
# install tree + URL_PSA bootstrap. Run from the repo root:
#   sh payload-menu/build.sh
# Verified recipe (notes/REALTIME-EMU.md stage-2 log):
#   zig cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
#     -fno-stack-protector -nostdlib -fno-unwind-tables \
#     -fno-asynchronous-unwind-tables -fPIC -c
#   zig ld.lld -m armelf_linux_eabi --entry _start \
#     --dynamic-linker /lib/ld-linux-armhf.so.3 --image-base 0x10000 \
#     --allow-shlib-undefined   (NEVER -z now: eglibc 2.18 ld.so segfaults)
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PM=payload-menu
OUT=$PM/build
ZIG=tools/zig/zig
ROOTFS=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
LIBC=$ROOTFS/lib/libc-2.18.so
LIBDL=$ROOTFS/lib/libdl-2.18.so

export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
mkdir -p "$ZIG_CACHE_DIR" "$ZIG_GLOBAL_CACHE_DIR" "$OUT"

echo "== compile agent =="
$ZIG cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
  -fno-stack-protector -nostdlib -fno-unwind-tables \
  -fno-asynchronous-unwind-tables -fPIC -c \
  -o "$OUT/nac_menu_agent.o" "$PM/agent/nac_menu_agent.c"

echo "== link agent (firmware eglibc 2.18, NO -z now) =="
$ZIG ld.lld -m armelf_linux_eabi --entry _start \
  --dynamic-linker /lib/ld-linux-armhf.so.3 --image-base 0x10000 \
  --allow-shlib-undefined \
  -o "$OUT/nac_menu_agent" "$OUT/nac_menu_agent.o" "$LIBC" "$LIBDL"

echo "== verify undefined symbols against firmware libs =="
if [ -x .venv/bin/python ]; then
.venv/bin/python - "$OUT/nac_menu_agent" "$ROOTFS" <<'PYEOF'
import sys
from elftools.elf.elffile import ELFFile
exe, rootfs = sys.argv[1], sys.argv[2]
def exports(p):
    with open(p, 'rb') as f:
        e = ELFFile(f)
        s = e.get_section_by_name('.dynsym')
        return set(sym.name for sym in s.iter_symbols() if sym['st_shndx'] != 'SHN_UNDEF')
libs = set()
for l in ("lib/libc-2.18.so", "lib/libdl-2.18.so", "lib/libpthread-2.18.so"):
    libs |= exports(rootfs + "/" + l)
with open(exe, 'rb') as f:
    e = ELFFile(f)
    s = e.get_section_by_name('.dynsym')
    undef = [sym.name for sym in s.iter_symbols()
             if sym['st_shndx'] == 'SHN_UNDEF' and sym.name]
missing = [u for u in undef if u not in libs]
print("undefined symbols:", " ".join(sorted(undef)))
if missing:
    print("MISSING from firmware libs:", " ".join(sorted(missing)))
    sys.exit(1)
print("OK: all undefined symbols resolve in firmware libc/libdl")
PYEOF
else
  echo "(.venv/bin/python missing — skipping symbol check; run it manually)"
fi

echo "== URL_PSA bootstrap (zone 0110, must be <= 100 bytes) =="
# The NAC browser loads URL_PSA at startup. If it is a data: URL, QtWebKit runs
# it as HTML. Our bootstrap opens the agent's WebSocket and eval()s whatever the
# agent pushes first — the agent auto-pushes menu.html right after the
# handshake, so the full page fits no matter its size (morcibacsi pattern).
PORT=8765
# Candidate bootstrap variants, best first. All are semantically correct:
# each opens the agent's ws and eval()s the first pushed frame (menu.html).
#  - ws://127.1:8765      -> glibc getaddrinfo resolves the 127.1 shorthand to
#                            127.0.0.1 (verified eglibc inet_aton behaviour)
#  - ws://127.0.0.1       -> port 80; the agent binds :80 as an alias listener
#                            when free (we run as root; nothing in the firmware
#                            binds 80)
# First variant that fits the 100-byte zone-0110 limit wins.
CAND=""
: > "$OUT/url_psa.variants.txt"
for U in "ws://127.1:$PORT" "ws://127.0.0.1" "ws://127.0.0.1:$PORT"; do
  for JS in \
    "new(WebSocket)('$U').onmessage=function(x){eval(x.data)}" \
    "new(WebSocket)('$U').onmessage=function(e){eval(e.data)}" ; do
    for TAG in '<svg/onload=' '<body onload=' ; do
      C="data:text/html,${TAG}${JS}>"
      L=${#C}
      echo "$L  $C" >> "$OUT/url_psa.variants.txt"
      if [ -z "$CAND" ] && [ "$L" -le 100 ]; then CAND="$C"; fi
    done
  done
done
if [ -z "$CAND" ]; then
  echo "FATAL: no bootstrap variant fits in 100 bytes (zone 0110 limit)" >&2
  exit 1
fi
LEN=${#CAND}
echo "bootstrap ($LEN bytes): $CAND"
printf '%s' "$CAND" > "$OUT/url_psa.txt"
echo "wrote $OUT/url_psa.txt ($LEN bytes, no trailing newline); all variants in url_psa.variants.txt"

echo "== assemble install tree =="
INST=$OUT/install
rm -rf "$INST"
mkdir -p "$INST/etc/nac-payloads/scripts" "$INST/etc/nac-menu" "$INST/bin"
cp "$PM/payloads/"*.json "$INST/etc/nac-payloads/"
cp "$PM/payloads/scripts/"*.sh "$INST/etc/nac-payloads/scripts/"
chmod +x "$INST/etc/nac-payloads/scripts/"*.sh
# menu page with the real bootstrap injected into the "Set URL_PSA" button
sed "s|__URL_PSA_BOOT__|$CAND|" "$PM/menu/menu.html" > "$INST/etc/nac-menu/menu.html"
cp "$OUT/nac_menu_agent" "$INST/bin/nac_menu_agent"
cat > "$INST/etc/nac-menu-agent.conf" <<EOF
# nac_menu_agent config (key=value)
# bind: 127.0.0.1 (default, on-car) or 0.0.0.0 (emulator tests via slirp hostfwd)
bind=${NAC_MENU_BIND:-127.0.0.1}
port=8765
ctrl_port=8766
payloads_dir=/etc/nac-payloads
state_dir=/run/nac-menu
menu_file=/etc/nac-menu/menu.html
pcl_lib=/usr/lib/libpersistence_client_library.so.7
# URL_PSA = zone 0110 Calibration_Fct_INTERNET, key ERG_OVIP_URL_PSA (100 bytes),
# persistence group ovip-core-ssw-diag-calibration — the same store the OBD
# diag tool (PyPSADiag, NAC key D91C) writes via DiagCalibration.
url_psa_enable=1
url_psa_app=ovip-core-ssw-diag-calibration
url_psa_key=ERG_OVIP_URL_PSA
url_psa_len=100
EOF
cat > "$INST/run-menu.sh" <<'EOF'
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
EOF
chmod +x "$INST/run-menu.sh"
cp "$OUT/url_psa.txt" "$INST/url_psa.txt"

echo "== done =="
ls -la "$OUT" "$INST"
echo "agent:   $OUT/nac_menu_agent"
echo "url_psa: $OUT/url_psa.txt ($LEN bytes)"
