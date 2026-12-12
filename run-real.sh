#!/bin/sh
# run-real.sh — the REAL NAC Wave 4 WHD infotainment OS in QEMU, clickable.
#
# Default lane: real stock HMI (1920x720 carousel + real status-bar/sidebar
# windows) AND real app processes, started on demand when you click a carousel
# tile. Every pixel is rendered by the shipped firmware binaries; the host
# viewer only places the app's real 1280x720 zone content at x=320 (the missing
# winston compositor's job) and supplies the missing master's show routing.
#
# Everything is RAM/disposable: QEMU snapshot=on, guest writes only to the
# initramfs overlay/tmpfs, no NAND/eMMC, no SWL, no firmware edits.
# Scoped instant-lane exception (notes/instant-boot-2026-11-28.md): --snapshot /
# --resume boot the SD slot from emulator-rt/images/nac-instant.qcow2 whose
# BACKING FILE is the read-only firmware rootfs-sd.img — QEMU opens backing
# files read-only, the base is never written (sha256 recorded before/after in
# every evidence JSON), and all guest writes stay in the gitignored overlay.
# vehicle_tested=false, installable=false.
#
# Usage:
#   ./run-real.sh                 # combined lane, tile router, Media app first
#   ./run-real.sh --build         # rebuild rt.cpio.gz first (after emulator-rt edits)
#   ./run-real.sh --scale 1       # native-size window (default 2 = half size)
#   ./run-real.sh --app           # the simpler proven single-app lane (no HMI)
#   ./run-real.sh --combined      # same as default (kept explicit)
#   ./run-real.sh --logs          # + live log window (verbose guest log mirror)
#   ./run-real.sh --home-bar      # + host window with the physical buttons
#                                 #   (HOME, AC, NAV, PHONE, MEDIA, SETTINGS,
#                                 #   DRIVE, APPS) driving the real stock paths
#   NAC_RT_VEHICLE=ice ./run-real.sh   # explicit ICE profile (owner's car):
#                                      # no EV hook/provider, mock reports ICE
#
# --logs starts tools/log_window.py against the run directory and enables
# NAC_RT_VERBOSE=1 for the guest (DLT + HMI_TAIL + DBUS_TRACE + the tagged
# log mirror). --home-bar starts tools/home_bar.py against the same run
# directory: it is an external input surface (no pixels inside the emulated
# frame) that drives the same stock paths a mouse click does. The default lane
# (neither flag) is unchanged.
#
#   ./run-real.sh --snapshot      # cold boot once, then QMP savevm <tag> into the
#                                 # qcow2 overlay (emulator-rt/images/nac-instant.qcow2,
#                                 # gitignored; firmware base never written) and exit
#   ./run-real.sh --resume        # interactive boot from that snapshot (-loadvm):
#                                 # real restored VM state, first carousel frame in
#                                 # seconds instead of ~65 s (see
#                                 # notes/instant-boot-2026-11-28.md)
#   NAC_RT_SNAPSHOT_TAG=<tag>     # snapshot tag for --snapshot/--resume (default nacready)
#
# Click map (WHD): Media top-left, Phone top-right, Nav middle-left,
# Apps/Internet middle-right, Settings bottom-left, Drive bottom-right.
# A click on the left/right sidebar while an app is shown returns to the HMI
# carousel (host HOME behaviour; the click still reaches the real HMI).
# App startup takes tens of seconds under TCG; the carousel stays visible until
# the app's first frame arrives.
set -eu
cd -- "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1

# ---- fleet slot policy (brief 2026-11-29) -----------------------------------
# Up to ten concurrent QEMUs. tools/qemu_gate.sh exports NAC_QEMU_SLOT (or a
# pinned NAC_QEMU_SLOT_PREF); slot N shifts every 55xx port by 100*(N-1).
# The park probe sits at +50 INSIDE the slot block, so it can never land on the
# next slot's stream base (slot 1 probe 5605, slot 2 5705, slot 3 5805).
# The numbers come from tools/qemu_slots.py, the single port map every lane
# uses -- this file keeps no second copy of the arithmetic. Fail closed if the
# map cannot be read: a wrong window would silently collide with another lane.
SLOT_PORTS=$(/usr/bin/python3 -c 'import sys; sys.path.insert(0,"tools"); import qemu_slots as q; s=q.resolve_slot() or 1; h=q.port_for("hmi",s); print(str(s)+"|"+str(h)+"|"+str(q.probe_port(s))+"|"+q.stream_names(s))' 2>/dev/null) || SLOT_PORTS=
case "$SLOT_PORTS" in
    [0-9]*'|'[0-9]*'|'[0-9]*'|'*=*) ;;
    *) echo "run-real.sh: cannot resolve the slot port map (tools/qemu_slots.py)" >&2; exit 2 ;;
esac
IFS='|' read -r SLOT PORT_BASE PARK_PROBE_PORT_DEFAULT STREAM_NAME_MAP <<EOF
$SLOT_PORTS
EOF
case "$SLOT" in [1-9]|10) : ;; *) echo "run-real.sh: NAC_QEMU_SLOT must be 1..10 (got $SLOT)" >&2; exit 2 ;; esac

MODE=combined
BUILD=0
SCALE=2
LOGS=0
HOME_BAR=0
RUN_DIR=
APP_PATH=/usr/bin/ovip/Media/MediaApp
RESUME=0
SNAPSHOT=0
TAG=${NAC_RT_SNAPSHOT_TAG:-nacready}
OVERLAY="$PWD/emulator-rt/images/nac-instant.qcow2"

while [ "$#" -gt 0 ]; do
    case "$1" in
        --build) BUILD=1; shift ;;
        --combined) MODE=combined; shift ;;
        --app) MODE=app; shift ;;
        --resume) RESUME=1; shift ;;
        --snapshot) SNAPSHOT=1; shift ;;
        --scale) SCALE=$2; shift 2 ;;
        --scale=*) SCALE=${1#--scale=}; shift ;;
        --app-path) APP_PATH=$2; shift 2 ;;
        --logs) LOGS=1; shift ;;
        --home-bar) HOME_BAR=1; shift ;;
        --snapshot) SNAPSHOT=1; shift ;;
        --resume) RESUME=1; shift ;;
        --run-dir) RUN_DIR=$2; shift 2 ;;
        --run-dir=*) RUN_DIR=${1#--run-dir=}; shift ;;
        -h|--help) sed -n '2,46p' "$0"; exit 0 ;;
        *) echo "run-real.sh: unknown option: $1" >&2; exit 2 ;;
    esac
done

# ---- vehicle profile (owner's car is ICE) -----------------------------------
# The ICE kind is the default now (pinned directly in the verified-defaults
# block, exactly as the evidence/astra-ice-drive-* runs did: NAC_RT_VEHICLE_KIND
# is forwarded verbatim and hooks gate on it). An explicit NAC_RT_VEHICLE /
# NAC_RT_NO_EV still resolves the full profile through tools/vehicle_profile.py
# and overrides the pin.
if [ -n "${NAC_RT_VEHICLE:-}" ] || [ -n "${NAC_RT_NO_EV:-}" ]; then
    vehicle_env=$(/usr/bin/python3 tools/vehicle_profile.py --sh) || exit 2
    eval "$vehicle_env"
fi

# ---- live log window (--logs) -----------------------------------------------
if [ "$LOGS" = 1 ]; then
    export NAC_RT_VERBOSE="${NAC_RT_VERBOSE:-1}"
    # The D-Bus tab needs the opt-in watcher (93-dbus-watch.sh); only the
    # --logs lane turns it on by default, the normal lane stays untouched.
    if [ -z "${NAC_RT_DBUS_WATCH:-}" ]; then export NAC_RT_DBUS_WATCH=1; fi
fi
if [ -z "$RUN_DIR" ] && { [ "$LOGS" = 1 ] || [ "$HOME_BAR" = 1 ]; }; then
    if [ "$LOGS" = 1 ]; then
        RUN_DIR=$(mktemp -d "${TMPDIR:-/tmp}/nac-logs-XXXXXX")
    else
        # Keep the lane directory discoverable by tools/home_bar.py (its
        # auto-detect looks for the newest live nac-visible-*/nac-logs-*).
        RUN_DIR=$(mktemp -d "${TMPDIR:-/tmp}/nac-visible-XXXXXX")
    fi
fi
if [ "$LOGS" = 1 ]; then
    mkdir -p "$RUN_DIR"
    /usr/bin/python3 tools/log_window.py --run-dir "$RUN_DIR" \
        >"$RUN_DIR/log_window.log" 2>&1 &
    echo "run-real.sh: live log window pid $! (run dir $RUN_DIR)" >&2
fi

# ---- instant-boot snapshot management --------------------------------------
# --snapshot: automated create run (owns the QEMU gate, headless witness, QMP
# savevm once the real carousel is up + a real frame arrived, then exits).
if [ "$SNAPSHOT" = 1 ]; then
    exec /usr/bin/python3 -u tools/instant_boot.py --mode create --label "${NAC_RT_SNAPSHOT_LABEL:-manual}" --tag "$TAG" --overlay "$OVERLAY"
fi
# --resume: interactive boot from the snapshot. ONE pinned launch manifest:
# the same profile tools/instant_boot.py captured at --snapshot time is
# exported here (export-profile) and the manifest is verified (mode check)
# before QEMU starts; any drift (qemu build, SMP/RAM/tablet, base or initrd
# digest, overlay backing chain, missing tag) aborts the resume.
if [ "$RESUME" = 1 ]; then
    if [ ! -f "$OVERLAY" ]; then
        echo "run-real.sh --resume: no overlay $OVERLAY" >&2
        echo "  create it first: ./run-real.sh --snapshot   (cold boot once, then savevm)" >&2
        exit 2
    fi
    eval "$(/usr/bin/python3 -u tools/instant_boot.py --mode export-profile --tag "$TAG" --overlay "$OVERLAY" | grep '^NAC_RT_')"
    export NAC_RT_DISK_OVERLAY="$OVERLAY"
    export NAC_RT_LOADVM="$TAG"
    /usr/bin/python3 -u tools/instant_boot.py --mode check --tag "$TAG" --overlay "$OVERLAY" || {
        echo "run-real.sh --resume: manifest check failed; re-create with ./run-real.sh --snapshot" >&2
        exit 2
    }
    echo "run-real.sh --resume: -loadvm $TAG from $OVERLAY (base rootfs-sd.img stays read-only)" >&2
    # A rejected park knob must never reach a resume QEMU process: the capture
    # parked its bridge, so the release needs the bridge's own listener.
    case "${NAC_RT_STREAM_PARK_AUTO_S:-0}" in
        ''|*[!0-9]*) echo "run-real.sh --resume: NAC_RT_STREAM_PARK_AUTO_S must be whole seconds" >&2; exit 2 ;;
    esac
    # Kept at the guest env threshold: the restored console shows the state.
    # These are NOT exported (the park window belongs to the restored guest).
    case "${NAC_RT_STREAM_PARK_PORT:-0}" in
        ''|*[!0-9]*) echo "run-real.sh --resume: NAC_RT_STREAM_PARK_PORT must be a TCP port" >&2; exit 2 ;;
    esac
    echo "run-real.sh --resume: slot $SLOT ports $PORT_BASE-$((PORT_BASE+6)); post-restore release transports: console (UART, unproven), serial-ACK probe on port ${NAC_RT_STREAM_PARK_PORT:-$PARK_PROBE_PORT_DEFAULT}, bridge timer ${NAC_RT_STREAM_PARK_AUTO_S:-<bridge default 60>}s" >&2
    # The restored guest can only be PARKED if the bridge was already told to
    # listen (its park knob is read once, at library load, inside the running
    # HMI). Pre-enable it for this view-only session: the resumed guest is not
    # driven from outside anyway, so a park is the correct state for it.
    export NAC_RT_STREAM_PARK=1
    export NAC_RT_STREAM_PARK_PORT="${NAC_RT_STREAM_PARK_PORT:-$PARK_PROBE_PORT_DEFAULT}"
    export NAC_RT_STREAM_PARK_AUTO_S="${NAC_RT_STREAM_PARK_AUTO_S:-0}"
    # Release transport: QEMU owns this session's slirp, so the guest's probe
    # listener is reached through hostfwd. Exactly two arguments, added after
    # -loadvm; refused unless NAC_QEMU_EXTRA matches qemu_rt3's plain-argument
    # grammar. With NAC_RT_STREAM_PARK=0 the hook is inert (it returns early),
    # so the flag stays in the command line either way.
    export NAC_QEMU_EXTRA="-netdev,user,id=n0p,hostfwd=tcp::$NAC_RT_STREAM_PARK_PORT-:10.0.2.15:$NAC_RT_STREAM_PARK_PORT,-device,imx.enet,netdev=n0p"
    echo "run-real.sh --resume: probe forward host tcp::$NAC_RT_STREAM_PARK_PORT -> guest 10.0.2.15:$NAC_RT_STREAM_PARK_PORT" >&2
fi

# ---- image freshness (2026-12-12 visual-parity wave) ------------------------
# The default lane reuses emulator-rt/images/rt.cpio.gz, so guest edits (e.g.
# the 2c3e1ece hmi_statusbar_rw_pos() sidebar fix) silently boot stale pixels.
# If any packed guest payload is newer than the image, repack it once here;
# an explicit --build or a caller-set NAC_RT_SKIP_FRESHNESS=1 skips the check.
if [ "$BUILD" = 0 ] && [ -f emulator-rt/images/rt.cpio.gz ] \
   && [ "${NAC_RT_SKIP_FRESHNESS:-0}" != 1 ]; then
    NEWEST_SRC=$(find emulator-rt/guest-src emulator-rt/build emulator-rt/guest \
                      -type f -newer emulator-rt/images/rt.cpio.gz -print -quit 2>/dev/null || true)
    if [ -n "$NEWEST_SRC" ]; then
        echo "run-real.sh: guest payload newer than rt.cpio.gz ($NEWEST_SRC); repacking" >&2
        BUILD=1
    fi
fi

# ---- shared real-HMI environment (stock binaries, real WHD geometry) --------
export NAC_RT_W=1920 NAC_RT_H=720
# ---- verified defaults (owner-tested wins, wired as defaults) ----------------
# The verified opt-in evidence lanes are the default experience now.
# `: "${VAR:=value}"` fills only an UNSET slot, so every default below stays
# caller-overridable: an exported NAC_RT_SMP=2 (or any other value) wins.
#   NAC_RT_SMP=4 + NAC_RT_MEM=1G   multi-core TCG: fast boot + fast tile launch
#                                  (the old SMP=1 default cost ~3 min boots)
#   NAC_PROFILE_DET=1              deterministic ProfileManagement stub, no
#                                  intermittent master-ownership stall
#   NAC_RT_COMPOSE=1 + NAC_RT_STATUSBAR_SHOW=1
#                                  host-composited sidebars: Sidebar RW at
#                                  x=1600, gear icon on the RIGHT bar
#   NAC_MOCK_VEHICLE_CLOCK=1       G3 clock + temperature in the status bar
#   NAC_RT_DATETIME_DISP=1         G3 gate the clock/temp display needs:
#                                  hmi-start.sh seeds ERG_DSN_BTEL_DATE_TIME_DISP_000=01
#                                  through the real PCL client (plus the
#                                  ERG_OVIP_AD4_BTEL_T_EXT_000 temperature key,
#                                  NAC_DATETIMEDISP_TEMP=1) BEFORE the master
#                                  starts, so the status line renders the clock
#                                  and the outside temperature at all. Without
#                                  it the owner's console showed clock:.../
#                                  ext_temp:raw(...) published but the top
#                                  bar stayed black.
#   NAC_RT_VEHICLE_KIND=ice        the verified ICE Drive OBC mode (pinned
#                                  directly, as evidence/astra-ice-drive-*)
#   NAC_RT_DRIVE_OBC=1             Drive tile OBC content (with kind=ice)
#   NAC_RT_MMS_SERVICE=1 + NAC_TILE_MMS_MODE=jukebox
#                                  verified live MMS jukebox
# NAC_HOME_HKS / NAC_HOME_SSW / NAC_HOME_VUC stay opt-in: they are HOME-
# delivery diagnostics with no verified default value, and as NAC_HOME_* they
# ride the short export preamble anyway (never the 1015-byte entry line).
: "${NAC_RT_SMP:=4}"
: "${NAC_RT_MEM:=1G}"
: "${NAC_RT_FAST_BOOT:=1}"
: "${NAC_PROFILE_DET:=1}"
: "${NAC_RT_COMPOSE:=1}"
: "${NAC_RT_STATUSBAR_SHOW:=1}"
: "${NAC_MOCK_VEHICLE_CLOCK:=1}"
: "${NAC_RT_DATETIME_DISP:=1}"
: "${NAC_RT_VEHICLE_KIND:=ice}"
: "${NAC_RT_DRIVE_OBC:=1}"
: "${NAC_RT_MMS_SERVICE:=1}"
: "${NAC_TILE_MMS_MODE:=jukebox}"
export NAC_RT_SMP NAC_RT_MEM NAC_RT_FAST_BOOT NAC_PROFILE_DET NAC_RT_COMPOSE NAC_RT_STATUSBAR_SHOW \
       NAC_MOCK_VEHICLE_CLOCK NAC_RT_DATETIME_DISP NAC_RT_VEHICLE_KIND NAC_RT_DRIVE_OBC \
       NAC_RT_MMS_SERVICE NAC_TILE_MMS_MODE
# ---- end verified defaults ---------------------------------------------------

export NAC_RT_AEC_DEBUG=1
dbus_trace_explicit=${NAC_RT_DBUS_TRACE:+1}
dlt_explicit=${NAC_RT_DLT:+1}
hmi_tail_explicit=${NAC_RT_HMI_TAIL:+1}
export NAC_RT_DBUS_TRACE="${NAC_RT_DBUS_TRACE:-1}"
export NAC_RT_SCREEN_DEBUG="${NAC_RT_SCREEN_DEBUG:-1}"
# Keep the interactive lane's serial input reliable: the daemonized DLT client
# and the master log tail can flood the emulated UART and starve tile launches.
# Set NAC_RT_DLT=1 / NAC_RT_HMI_TAIL=1 to restore the raw log streams.
export NAC_RT_DLT="${NAC_RT_DLT:-0}"
export NAC_RT_HMI_TAIL="${NAC_RT_HMI_TAIL:-0}"
# NAC_RT_VERBOSE=1 turns on the verbose sources for one run: DLT, the HMI
# master tail and the D-Bus call trace (unless explicitly overridden above),
# plus the guest's tagged log mirror read by tools/log_window.py --logs.
export NAC_RT_VERBOSE="${NAC_RT_VERBOSE:-0}"
if [ "$NAC_RT_VERBOSE" = 1 ]; then
    [ -n "$dlt_explicit" ] || export NAC_RT_DLT=1
    [ -n "$hmi_tail_explicit" ] || export NAC_RT_HMI_TAIL=1
    [ -n "$dbus_trace_explicit" ] || export NAC_RT_DBUS_TRACE=1
fi

# ---- app lane: exactly the proven r18 lane ----------------------------------
if [ "$MODE" = app ]; then
    if [ "$HOME_BAR" = 1 ]; then
        echo "run-real.sh: --home-bar needs the combined lane (--app has no" \
             "carousel/sidebars); button bar skipped" >&2
    fi
    export NAC_RT_APP="$APP_PATH"
    echo "run-real.sh: single-app lane (real $APP_PATH, no HMI sidebars)" >&2
    set -- --mode app --console-commands --scale "$SCALE"
    [ "$BUILD" = 1 ] || set -- "$@" --skip-build
    if [ -n "$RUN_DIR" ]; then set -- "$@" --run-dir "$RUN_DIR"; fi
    exec /usr/bin/python3 -u tools/run_visible_emu.py "$@"
fi

# ---- combined lane: real HMI + on-demand real apps --------------------------
export NAC_RT_MODE=combined
# The bridge records sidebar roots only while tracing. Both layout flags
# select the G3 WHD host window and avoid grabbing the black secondary window.
export NAC_RT_TRACE_HMI="${NAC_RT_TRACE_HMI:-$NAC_RT_STATUSBAR_SHOW}"
export NAC_RT_STATUSBAR_REPARENT="${NAC_RT_STATUSBAR_REPARENT:-$NAC_RT_STATUSBAR_SHOW}"
export NAC_RT_STATUSBAR_SHARED_LAYOUT="${NAC_RT_STATUSBAR_SHARED_LAYOUT:-$NAC_RT_STATUSBAR_REPARENT}"
# The bridge's reparent helper checks presence, even for the string "0".
if [ "$NAC_RT_STATUSBAR_REPARENT" = 0 ]; then unset NAC_RT_STATUSBAR_REPARENT; fi
# Keep serial tile commands on the viewer's slot even with a stale parent env.
export NAC_TILE_PORT_BASE="$PORT_BASE"
export NAC_RT_CAROUSEL_TEST=1
export NAC_RT_CAROUSEL_KEEP_OPEN=1
export NAC_RT_PEUGEOT_WELCOME=1
export NAC_RT_SUPPRESS_ONOFF=1
export NAC_RT_PAYLOAD_MENU=0
export NAC_RT_NAVIGATE=0
export NAC_RT_WHDSHELL=0
# The tile lane launches the visible SettingsApp; the offscreen status-line
# instance would own com.ovip.interHMI.Communication.SettingsHMI first.
export NAC_RT_SIDEBAR_SETTINGS_APP=0
export NAC_RT_APPS="${NAC_RT_APPS:-auto}"

echo "run-real.sh: REAL NAC WHD OS + real apps (RAM/disposable)" >&2
echo "  lane: combined  slot=$SLOT hmi=$PORT_BASE apps=$((PORT_BASE+1))..$((PORT_BASE+6))  scale=$SCALE" >&2
echo "  real: stock HMI carousel + status-bar windows; shipped app binaries" >&2
echo "  debug stand-in: AEC registration service (NAC_RT_AEC_DEBUG=1)" >&2
echo "  absent: radio antenna, car bus, winston GPU compositor (host composes)" >&2
echo "  vehicle_tested=false  installable=false" >&2

# ---- physical quick-switch button bar (--home-bar) --------------------------
# A separate HOST window (tools/home_bar.py): it injects the stock sidebar HOME
# click through the lane viewer and queues the other buttons into the guest's
# real launcher. It never draws into the emulated frame. The viewer's end of the
# control channel is enabled by this flag (NAC_RT_HOME_BAR=1), so more bar
# windows can attach later: python3 tools/home_bar.py --run-dir <dir>
if [ "$HOME_BAR" = 1 ]; then
    export NAC_RT_HOME_BAR=1
    mkdir -p "$RUN_DIR"
    /usr/bin/python3 tools/home_bar.py --run-dir "$RUN_DIR" \
        >"$RUN_DIR/home_bar.log" 2>&1 &
    echo "run-real.sh: physical button bar pid $! (run dir $RUN_DIR)" >&2
fi

set -- --mode combined --console-commands --tile-router \
    --ports "$PORT_BASE-$((PORT_BASE + 6))" \
    --stream-names "$STREAM_NAME_MAP" \
    --scale "$SCALE"
if [ "$RESUME" = 1 ]; then
    # The restored guest cannot be driven from outside (no serial input path):
    # an automated click/HOME session would claim nothing it can prove. Show
    # the live restored frame view-only instead; every proof of the restore
    # itself belongs to tools/instant_boot.py --mode resume.
    set -- "$@" --watch
fi
[ "$BUILD" = 1 ] || set -- "$@" --skip-build
if [ -n "$RUN_DIR" ]; then set -- "$@" --run-dir "$RUN_DIR"; fi
exec /usr/bin/python3 -u tools/run_visible_emu.py "$@"
