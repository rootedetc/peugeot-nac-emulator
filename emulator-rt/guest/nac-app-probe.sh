#!/bin/sh
# Diagnostic probe (guest side) for the real-app lane: query and drive the REAL
# NSM LifecycleControl so the stock master can reach application mode 3 (the
# state its own log calls "mode 3 is active"). Short invocation from the
# console-command channel: sh /tmp/nac/nac-app-probe.sh
# Nothing here is vehicle code; it only exercises the guest's own D-Bus API in
# the disposable QEMU snapshot (notes/REAL-APPS.md).

NSM=org.genivi.NodeStateManager
LC=/org/genivi/NodeStateManager/LifecycleControl
CONS=/org/genivi/NodeStateManager/Consumer
SEND="dbus-send --system --print-reply --reply-timeout=3000"

echo MODE_BEGIN
$SEND --dest=$NSM $CONS $NSM.Consumer.GetApplicationMode 2>&1 | tail -3
$SEND --dest=$NSM $CONS $NSM.Consumer.GetNodeState 2>&1 | tail -3
echo TRY_MODE_INT
$SEND --dest=$NSM $LC $NSM.LifecycleControl.SetApplicationMode int32:3 2>&1 | tail -3
echo TRY_MODE_UINT
$SEND --dest=$NSM $LC $NSM.LifecycleControl.SetApplicationMode uint32:3 2>&1 | tail -3
echo POST_MODE
$SEND --dest=$NSM $CONS $NSM.Consumer.GetApplicationMode 2>&1 | tail -3
echo TRY_NODESTATE
for v in 1 2 3 4 5; do
    $SEND --dest=$NSM $LC $NSM.LifecycleControl.SetNodeState int32:$v 2>&1 | tail -2
done
echo POST_STATE
$SEND --dest=$NSM $CONS $NSM.Consumer.GetNodeState 2>&1 | tail -3
echo TRY_MODE_AGAIN
for v in 3 4; do
    $SEND --dest=$NSM $LC $NSM.LifecycleControl.SetApplicationMode int32:$v 2>&1 | tail -2
done
echo MODE_DONE
