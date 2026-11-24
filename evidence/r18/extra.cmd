( i=0; while [ $i -lt 200 ]; do sh /tmp/nac/nac-app-show.sh >>/tmp/nac-as-loop.log 2>&1; sleep 12; i=$((i+1)); done ) >/tmp/nac-as-host.log 2>&1 &
