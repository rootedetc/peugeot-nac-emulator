#!/bin/sh
# Attach to the QEMU gdbstub, continue until the guest stops (SIGSEGV), dump bt.
# usage: GDB_PORT=1235 sh tools/gdb_bt.sh   (run as background job right after qemu_rt2.py)
PORT="${GDB_PORT:-1235}"
exec /usr/bin/lldb -b \
  -o "gdb-remote 127.0.0.1:$PORT" \
  -o 'continue' \
  -o 'bt' \
  -o 'register read pc lr sp r0 r1 r2 r3' \
  -o 'x/8i $pc' \
  -o 'detach' \
  -o 'quit'
