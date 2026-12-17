#!/bin/sh
# Post-report only. Read retained stock DLT without subscribing to any
# device input. A missing log record cannot establish a rejected command.
# Guest BusyBox 1.21.1 requires -t (see stock dlt.service.d/sem-dlt.conf).
observe_dlt() {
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
            read -r began rest < /proc/uptime || began=unknown
            echo "decoder_began=$began"
            /usr/bin/timeout -t 15 /usr/bin/dlt-convert -a "$f" 2>/dev/null
            rc=$?
            read -r now rest < /proc/uptime || now=unknown
            echo "decoder_rc=$rc $now"
        } | awk -v start="$start" -v stop="$stop" '
            function seconds(x) { return x ~ /^[0-9]+([.][0-9]+)?$/ }
            function limit(k, in_window) {
                return in_window ? 12 : (k=="life" || k=="control" ? 16 : 4)
            }
            function counts(n, cap) { return (n+0) "/" (n > cap ? cap : n+0) }
            BEGIN {
                fallback_limit = 16
                valid = seconds(start) && seconds(stop) && stop+0 >= start+0
                low = int(start*10000+0.5)
                high = int((stop+10)*10000+0.5)
            }
            /^decoder_began=/ { split($1, parts, "="); began=parts[2]; next }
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
                if (line ~ /applicationstarted|applicationpaused|useron|visualoff/) kind="life"
                # Keep the shipped ControlService observer separate so an
                # early registration is retained when input logs are busy.
                else if ($8=="CTLS" && ($7=="UIMP" || $7=="UIAP") &&
                         line ~ /onregistrationfinished|onavailableupdatesforapplication|oncallerror|systemstate|notifyclienttochangestate/) kind="control"
                else if (line ~ /commandreceived|readcommand|triggercommand|acceptinput|sswfilter|hmicommand|vuc_key|unsuported|triggercachedkey|processinputevent/) kind="input"
                else if (line ~ /runup|zoneschanged|playerstate/) kind="state"
                else if (line ~ /fallbackluc|luctimedout|showmainscreen|internalpanel|blackpanel|loadingpanel/) kind="panel"
                else if (line ~ /hmi_2115|menupopup_generalmenu|onoff_0017_moduleischarging|carousel|requestshow/) kind="screen"
                else if (($7=="UIMP" || $7=="UIAP") && ($8=="CMgr" || $8=="HMCL")) kind="input"
                else next
                total++
                inside = valid && timed && $4+0 >= low && $4+0 <= high
                # Bound both candidate sets before validating the file clock.
                if (++seen[kind] <= fallback_limit) fallback[total]=1
                # Stop is the last HOME window timestamp: initial or retry.
                post_window = valid && timed && (kind=="screen" || kind=="panel") && $4+0 >= stop*10000 && $4+0 <= (stop+60)*10000
                if (post_window && ++post_window_seen[kind] <= 12) post_window_selected[total]=1
                # Independent per-name caps keep generic chatter and either
                # named stream from exhausting the other stream allowance.
                named_window = valid && timed && $4+0 >= stop*10000 && $4+0 <= (stop+60)*10000
                if (named_window && line ~ /hmi_2115|menupopup_generalmenu/ && ++named_seen["menu"] <= 12) named_selected[total]=1
                if (named_window && line ~ /onoff_0017_moduleischarging/ && ++named_seen["charging"] <= 12) named_selected[total]=1
                if (++bucket[kind,inside] <= limit(kind,inside)) selected[total]=1
                if (total in fallback || total in selected || total in post_window_selected || total in named_selected)
                    rows[total]=kind " " substr($0,1,280)
            }
            END {
                lag=now-latest/10000
                aligned = valid && seconds(now) && now+0 >= stop+0 && latest>0 && lag>=-0.02 && lag<=15
                print "NAC_HOME_DLT_CLOCK mode=" (aligned ? "window" : "fallback"), "before=" start, "after=" stop, "tail_s=10", "latest_ticks=" latest+0, "uptime=" now
                # This cutoff describes timestamps observed, not exhaustive DLT
                # delivery; decoding a live file can miss buffered records.
                if (aligned && seconds(began) && began+0 >= stop+0 && status=="decoder_rc=0") {
                    cutoff = began < latest/10000 ? began : latest/10000
                    if (cutoff > stop+60) cutoff=stop+60
                    printf "NAC_HOME_DLT_POST_WINDOW_COVERAGE cutoff=%.4f target=%.4f reached_target=%s\n", cutoff, stop+60, (cutoff >= stop+60 ? "yes" : "no")
                } else print "NAC_HOME_DLT_POST_WINDOW_COVERAGE cutoff=unknown target=" (valid ? stop+60 : "unknown") " reached_target=no"
                for (i=1; i<=total; i++) {
                    if (aligned ? ((i in selected) || (i in post_window_selected) || (i in named_selected)) : (i in fallback)) {
                        print "NAC_HOME_DLT", rows[i]
                        shown++
                    }
                }
                # Matched/shown per bucket, including zeroes. A stale file
                # clock permits only whole-file counts, never window claims.
                n = split("life control input state panel screen", kinds, " ")
                for (i=1; i<=n; i++) {
                    k = kinds[i]
                    if (aligned)
                        print "NAC_HOME_DLT_COUNTS", k, "outside=" counts(bucket[k,0],limit(k,0)), "inside=" counts(bucket[k,1],limit(k,1))
                    else
                        print "NAC_HOME_DLT_COUNTS", k, "fallback=" counts(seen[k],fallback_limit)
                }
                if (aligned) {
                    print "NAC_HOME_DLT_POST_WINDOW_COUNTS panel=" counts(post_window_seen["panel"],12), "screen=" counts(post_window_seen["screen"],12)
                    print "NAC_HOME_DLT_POST_WINDOW_NAMED_COUNTS menu=" counts(named_seen["menu"],12), "charging=" counts(named_seen["charging"],12)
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

observe_dlt &
decoder=$!
observe_pages
wait "$decoder"
