#!/bin/sh
# Post-report only. Read retained stock DLT without subscribing to any
# device input. A missing log record cannot establish a rejected command.
observe_dlt() {
    count=0
    for f in /tmp/dltoffline/*.dlt; do
        [ -f "$f" ] || continue
        count=$((count+1))
        echo "NAC_HOME_DLT_BEGIN file=$f"
        {
            /usr/bin/timeout 15 /usr/bin/dlt-convert -a "$f" 2>/dev/null
            echo "decoder_rc=$?"
        } | awk '
            /^decoder_rc=/ { print "NAC_HOME_DLT_END", $0, "matches=" total+0; next }
            {
                line=tolower($0)
                if (line ~ /commandreceived|readcommand|triggercommand|acceptinput|sswfilter|hmicommand|vuc_key/) kind="input"
                else if (line ~ /applicationstarted|useron|runup|zoneschanged|playerstate/) kind="state"
                else if (line ~ /fallbackluc|luctimedout|showmainscreen|internalpanel|blackpanel|loadingpanel/) kind="panel"
                else if (line ~ /hmi_2115|carousel|requestshow/) kind="screen"
                else next
                total++
                if (++seen[kind] <= 16)
                    print "NAC_HOME_DLT", kind, substr($0,1,280)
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
    set -- $(dd if=/dev/fb0 bs="$stride" skip="$1" count=4 2>/dev/null | cksum)
    if [ "$#" = 2 ] && [ "$2" = "$((stride*4))" ]; then
        printf '%s' "$1"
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
    command -v cksum >/dev/null || { echo NAC_HOME_FB_SKIP=cksum; return; }
    i=0
    while [ "$i" -lt 30 ]; do
        read -r t rest < /proc/uptime
        before=$(sample "$fb/pan")
        a=$(band 360)
        b=$(band 1080)
        after=$(sample "$fb/pan")
        echo "NAC_HOME_FB t=$t before=$before after=$after rows=360-363 crc0=$a crc1=$b"
        i=$((i+1))
        sleep 2
    done
}

observe_dlt &
decoder=$!
observe_pages
wait "$decoder"
