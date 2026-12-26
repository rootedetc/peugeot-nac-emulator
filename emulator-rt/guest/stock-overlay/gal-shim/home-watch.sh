#!/bin/sh
# Post-report only. Read retained stock DLT without subscribing to any
# device input. A missing log record cannot establish a rejected command.
# Guest BusyBox 1.21.1 requires -t (see stock dlt.service.d/sem-dlt.conf).
observe_dlt() {
    # dlt-convert of the retained offline trace can occupy a TCG vCPU for
    # longer than the stock MenuPopup 7000 ms auto-close. Drop priority so
    # Wayland/HMI can still paint a counted HOME carousel. Tests replace
    # the convert command itself and ignore this best-effort renice.
    renice 19 $$ >/dev/null 2>&1 || true
    start=unknown stop=unknown
    if [ -r /run/nac-home-window ]; then
        read -r start stop < /run/nac-home-window || start=unknown
    fi
    count=0
    for f in /tmp/dltoffline/*.dlt; do
        [ -f "$f" ] || continue
        count=$((count+1))
        echo "NAC_HOME_DLT_BEGIN file=$f"
        {
            /usr/bin/timeout -t 15 /usr/bin/dlt-convert -a "$f" 2>/dev/null
            rc=$?
            read -r now rest < /proc/uptime || now=unknown
            echo "decoder_rc=$rc $now"
        } | awk -v start="$start" -v stop="$stop" '
            function seconds(x) { return x ~ /^[0-9]+([.][0-9]+)?$/ }
            BEGIN {
                valid = seconds(start) && seconds(stop) && stop+0 >= start+0
                low = int(start*10000+0.5)
                high = int((stop+10)*10000+0.5)
                limit = 256
                show_limit = 64
                show_n = 0
            }
            /^decoder_rc=/ { status=$1; now=$2; next }
            {
                # dlt-convert -a: field 4 is guest uptime in 100 us ticks.
                timed = ($1 ~ /^[0-9]+$/ && $4 ~ /^[0-9]+$/ && $6=="ECU1")
                if (timed && $4+0 > latest) latest=$4+0
                line=tolower($0)
                # Lifecycle lines (applicationStarted/Paused, onEnterUserOnState,
                # onEnterVisualOffState) get their own bucket: they fire at most
                # a few times per boot, mostly before the HOME window, where the
                # old state bucket kept only 4 rows. W87 carousel-gate observer.
                if ($7=="CLAP" && line ~ /air_conditioning|climateacfunctionlogic/) kind="ac"
                else if (line ~ /applicationstarted|applicationpaused|useron|visualoff/) kind="life"
                # Keep the shipped ControlService observer separate so an
                # early registration is retained when input logs are busy.
                else if ($8=="CTLS" && ($7=="UIMP" || $7=="UIAP") &&
                         line ~ /onregistrationfinished|onavailableupdatesforapplication|oncallerror|systemstate|notifyclienttochangestate/) kind="control"
                else if (line ~ /commandreceived|readcommand|triggercommand|acceptinput|sswfilter|hmicommand|vuc_key|unsuported|triggercachedkey|processinputevent/) kind="input"
                else if (line ~ /runup|zoneschanged|playerstate/) kind="state"
                # Post-HOME loading-panel restoration is logged outside the
                # HOME window; keep the stock panel/QML lifecycle strings too.
                else if (line ~ /fallbackluc|luctimedout|showmainscreen|internalpanel|blackpanel|loadingpanel|moduleischarging|onoff_0017|sltshowpanel|slthidepanel/) kind="panel"
                # Late tile taps emit requestShow/focus after the 256-row
                # screen bucket is already full of boot QML. Keep the last
                # show_limit of those lines so Media/Climate/Settings
                # requestShow is not dropped (W24/W25 overflow >800).
                else if (line ~ /requestshow|sgnfocuschanged|applicationchanged|onfocusableitemclicked/) kind="show"
                else if (line ~ /hmi_2115|carousel|requestshow|generalselectionmenu|menupopup_generalmenu|selectapptimer|activatecurrentfocusitem|selectnextapp/) kind="screen"
                else if (($7=="UIMP" || $7=="UIAP") && ($8=="CMgr" || $8=="HMCL")) kind="input"
                else if (line ~ /climate/ || $7=="CLAP") kind="climate"
                else next
                total++
                inside = valid && timed && $4+0 >= low && $4+0 <= high
                # Retain enough cases per kind that late loading-panel
                # restoration records are not dropped after early startup
                # chatter. A 147-match real log fits each 256 slot.
                if (kind=="show") {
                    show_n++
                    show_idx[show_n]=total
                } else {
                    if (++seen[kind] <= limit) fallback[total]=1
                    if (++bucket[kind,inside] <= limit) selected[total]=1
                }
                if (total in fallback || total in selected || kind=="show")
                    rows[total]=kind " " substr($0,1,1000)
            }
            END {
                lag=now-latest/10000
                aligned = valid && seconds(now) && now+0 >= stop+0 && latest>0 && lag>=-0.02 && lag<=15
                print "NAC_HOME_DLT_CLOCK mode=" (aligned ? "window" : "fallback"), "before=" start, "after=" stop, "tail_s=10", "latest_ticks=" latest+0, "uptime=" now
                show_first = show_n - show_limit + 1
                if (show_first < 1) show_first = 1
                for (j=show_first; j<=show_n; j++) {
                    fallback[show_idx[j]]=1
                    selected[show_idx[j]]=1
                }
                for (i=1; i<=total; i++) {
                    if (aligned ? (i in selected) : (i in fallback)) {
                        print "NAC_HOME_DLT", rows[i]
                        shown++
                    }
                }
                print "NAC_HOME_DLT_END", status, "matches=" total+0, "shown=" shown+0, "overflow=" total-shown
            }'
        [ "$count" -lt 2 ] || break
    done
    echo "NAC_HOME_DLT_FILES scanned=$count limit=2"
}

sample() {
    value=unknown
    if [ -r "$1" ]; then read -r value < "$1" || value=unknown; fi
    printf '%s' "$value"
}

# Sample the same horizontal band on each page. Verify byte count so an
# unsupported fb read never produces a plausible checksum of empty data.
band() {
    if dd if=/dev/fb0 bs="$stride" skip="$1" count=4 2>/dev/null > "$scratch" &&
       [ "$(wc -c < "$scratch")" -eq "$((stride*4))" ] &&
       digest=$(/usr/bin/sha256sum < "$scratch"); then
        digest=${digest%% *}
        case "$digest" in
            *[!0-9a-f]*) printf unknown ;;
            *) if [ "${#digest}" = 64 ]; then printf '%s' "$digest"; else printf unknown; fi ;;
        esac
    else
        printf unknown
    fi
}

observe_pages() {
    fb=/sys/class/graphics/fb0
    size=$(sample "$fb/virtual_size")
    stride=$(sample "$fb/stride")
    bpp=$(sample "$fb/bits_per_pixel")
    echo "NAC_HOME_FB_LAYOUT virtual=$size stride=$stride bpp=$bpp"
    case "$size:$stride:$bpp" in
        1920,1440:7680:32|1920,1440:3840:16) ;;
        *) echo NAC_HOME_FB_SKIP=layout; return ;;
    esac
    # The guest has sha256sum but no cksum. Reuse one private tmpfs band.
    [ -x /usr/bin/sha256sum ] || { echo NAC_HOME_FB_SKIP=sha256sum; return; }
    scratch=$(mktemp /run/nac-home-band.XXXXXX) || { echo NAC_HOME_FB_SKIP=tmpfs; return; }
    trap 'rm -f "$scratch"' EXIT
    trap 'exit 0' TERM INT
    i=0
    while [ "$i" -lt 30 ]; do
        read -r t rest < /proc/uptime
        before=$(sample "$fb/pan")
        a=$(band 360)
        b=$(band 1080)
        after=$(sample "$fb/pan")
        if [ "$a" = unknown ] || [ "$b" = unknown ]; then
            echo "NAC_HOME_FB_ERROR=read_or_checksum t=$t"
        fi
        echo "NAC_HOME_FB t=$t before=$before after=$after rows=360-363 sha256_0=$a sha256_1=$b"
        i=$((i+1))
        sleep 2
    done
}

(
    observe_dlt
    if [ "${1:-}" = carousel ]; then
        pass=0
        while [ "$pass" -lt 10 ]; do
            # Leave a dump-idle gap longer than the 7 s carousel popup so a
            # counted HOME after Climate/Drive can paint before auto-close.
            sleep 45
            for name in com.ovip.hmi.ClimateService com.ovip.hmi.ClimateHMIService; do
                reply=$(dbus-send --system --print-reply --reply-timeout=2000 --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner "string:$name" 2>&1)
                rc=$?
                echo "NAC_HOME_OWNER uptime=$(cut -d' ' -f1 /proc/uptime) name=$name rc=$rc" "$(echo "$reply" | tail -1)"
            done
            observe_dlt
            pass=$((pass+1))
        done
    fi
) &
decoder=$!
observe_pages
wait "$decoder"
