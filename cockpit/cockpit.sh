#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-or-later
# Native-QEMU adapter or standalone demo; see PORT.md.
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || exit 1
exec "${PYTHON:-python3}" "$here/native_cockpit.py" "$@"
