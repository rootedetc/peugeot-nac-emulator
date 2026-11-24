#!/bin/sh
# Decompile key NAC binaries with Ghidra headless. Requires tools/jdk21 ready.
set -e
cd /Users/marko/Documents/peugeot
GH=tools/ghidra/ghidra_12.2_PUBLIC/support/analyzeHeadless
export JAVA_HOME=/Users/marko/Documents/peugeot/tools/jdk25/Contents/Home
export HOME=/Users/marko/Documents/peugeot/tools/fakehome
mkdir -p "$HOME"
export JDK_JAVA_OPTIONS="-Duser.home=/Users/marko/Documents/peugeot/tools/fakehome -Djava.io.tmpdir=/tmp"
ROOT=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
OUT=decomp
mkdir -p $OUT /tmp/ghproj
run() { # name relpath
  name=$1; rel=$2
  [ -f "$OUT/$name.c" ] && { echo "skip $name"; return; }
  echo "== decompiling $name"
  rm -rf /tmp/ghproj/$name; mkdir -p /tmp/ghproj/$name
  $GH /tmp/ghproj $name -import "$ROOT/$rel" -postScript DecompileAll.java "/Users/marko/Documents/peugeot/$OUT/$name.c" -scriptPath /Users/marko/Documents/peugeot/tools > /tmp/ghidra-$name.log 2>&1 || echo "FAILED $name (see /tmp/ghidra-$name.log)"
  grep -o "decompiled [0-9]*/[0-9]* functions.*" /tmp/ghidra-$name.log | tail -1
}
run libswlprodext usr/lib/libswlprodext.so
run libsecuUtils usr/lib/libsecuUtils.so
run swl-manager usr/bin/swl-manager
run sem_dm_server usr/bin/sem_dm_server
run HABInfo usr/bin/HABInfo
run ProdSwlUtils usr/bin/ProdSwlUtils
run efsValidator usr/bin/efsValidator
run DiagSvcPlfCoding usr/bin/DiagSvcPlfCoding
run libUIFwkTelecoding usr/lib/ovip/UIFramework/UIFwkTelecoding/libUIFwkTelecoding.so.1.0.0
run libDisplayConfigurationLib usr/lib/libDisplayConfigurationLib.so
run libAndroidAutoAppLogic usr/lib/ovip/Android/libAndroidAutoAppLogic.so
run usbserial_ko "lib/modules/3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56/kernel/drivers/usb/serial/usbserial.ko"
run pl2303_ko "lib/modules/3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56/kernel/drivers/usb/serial/pl2303.ko"
echo ALL_DONE
ls -la $OUT
run libCarPlayAL usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0
run libCarPlayAppFwkService usr/lib/ovip/AppFwk/Domains/libCarPlayAppFwkService.so
run libCarPlayDBusAdaptor usr/lib/ovip/AppFwk/Domains/libCarPlayDBusSvcAdaptorPlugin.so
run libcarplayapi usr/lib/libcarplayapi.so.1.0.0
