#!/bin/sh
cd /workspace/github__rootedetc__peugeot-nac-emulator
export PATH=$HOME/.local/bin:$HOME/.local/qemu/usr/bin:$PATH
export NAC_QEMU=$HOME/.local/qemu/usr/bin/qemu-system-arm
export LD_LIBRARY_PATH=$HOME/.local/qemu/usr/lib/x86_64-linux-gnu:$HOME/.local/qemu/usr/lib
export NAC_RT_ASSETS_STAGED=1 NAC_QEMU_SLOTS=1 NAC_QEMU_SLOT_PREF=1 NAC_QEMU_SLOT=1
export NAC_RT_PORT=5555 NAC_RT_HMI_PORT=5555 NAC_RT_APP_PORT_BASE=5556
exec env NAC_RT_SMP=2 NAC_RT_TCG_THREAD=multi NAC_RT_DBUS_TRACE=0 \
 NAC_INSTANT_HMI_TAIL=1 IB_DEADLINE=900 IB_WALL_DEADLINE_S=900 \
 /usr/bin/python3 -u tools/instant_boot.py --mode resume --label sbx-resume2
