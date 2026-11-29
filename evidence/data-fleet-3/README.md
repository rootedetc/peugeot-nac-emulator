# data-fleet-3 — run 3: NO-CLAIM (provider hook still not reaching the guest)

**Lane:** `zeron/fleet-data` · **Slot:** 1 (`NAC_QEMU_SLOT_PREF=1`), `NAC_RT_SMP=1`
**Verdict:** `no-claim` — same datum as run 2, now with a fail-closed verdict
that refuses to call it a pass.

## Command

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_SMP=1 NAC_TILE_MMS_MODE=mock \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-fleet-3 --secs 900
```

## Result (summary.json, verbatim values)

```json
"pass": false, "reason": "provider_never_started",
"media_pixels": 10712, "stream_connected": false,
"provider_name_owned": false, "provider_busy": false,
"provider_ready": false, "provider_calls": 0,
"app_launch": true, "app_show": true
```

Markers:

```
NAC_TILE_LUC_SET_APP_MARKER created=1
NAC_TILE_APP_LAUNCH tile=media pid=2401 port=5556 bin=/usr/bin/ovip/Media/MediaApp
NAC_TILE_APP_SHOW_SENT tile=media
NAC_MMS_QUEUED tile=media
```

There is **no** `NAC_MMS_PROVIDER_*` line anywhere in the console.

## What is proved

* The shipped `MediaApp` **opens and renders** through the stock path
  (`APP_LAUNCH` → `SHOW_SENT`), and its own bridge reports
  `NAC_RT_GLDIAG swap#0/#1 … renderer=Gallium 0.4 on softpipe`, i.e. it is
  alive and swapping real frames.
* The provider name is genuinely unowned: an explicit probe returned
  `org.freedesktop.DBus.NameHasOwner string:com.contiautomotive.Multimedia`
  → **`boolean false`**.

## What is NOT proved

Media list content. The provider hook never ran, so no `MOCK_CALL` member list
exists. `provider_calls=0` is **not** evidence that the app does not use
`IMediaServices` — it only says the stand-in was absent.

## Why the frame is 10712 px and why that is not a pass

`03-media-noshow.png` is again the **carousel**; `stream_connected=false`, so
the run-2 fix correctly refused it. (The 10712 figure is the same HMI frame as
runs 1–2: the 5556 listener holds HMI-derived content until the app connects.)

## Correction to the run-2 diagnosis

Run 2 concluded that renaming the knob to `NAC_TILE_MMS_MODE` fixed delivery.
**It did not.** Run 3 passes the prefixed name and the hook still did not run.
Verified offline, so the remaining gap is inside the guest:

* gate side is correct — `split_diag_env({'NAC_TILE_MMS_MODE':'mock'})` puts it
  in the preamble and `diag_export_lines()` yields `export NAC_TILE_MMS_MODE=mock`;
* `hmi-start.sh` writes `NAC_TILE_MMS_MODE=%s` into `/tmp/nac-tile-diag.env` and
  the launcher re-exports it;
* calling `start_media_provider` directly with `NAC_TILE_MMS_MODE=mock` works
  (`NAC_MMS_PROVIDER_ENV mode=mock`, then the expected
  `NAC_MMS_PROVIDER_MISSING` path when no `.so` is staged).

So source is consistent end to end and the discrepancy is only visible at
runtime. I stopped reasoning and added instrumentation instead of guessing again.

## Instrumentation added for run 4

`start_media_provider()` now logs, as its first action:

```
NAC_MMS_PROVIDER_ENV mode=<value|unset> alias=<value|unset> diagenv=present|absent
NAC_MMS_PROVIDER_OFF mode=<value|unset>      (when the hook declines)
```

This turns the mystery into a measurement: run 4 either prints `mode=mock` (and
the provider starts, or `MISSING` names the path) or prints `mode=unset`, which
localises the fault to the chroot-shell env and not to the launcher.

## Next discriminating observation (run 4)

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_SMP=1 NAC_TILE_MMS_MODE=mock \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-fleet-4 --secs 900
```

Read `NAC_MMS_PROVIDER_ENV` first; everything else follows from it.

`vehicle_tested=false`, `installable=false`.
