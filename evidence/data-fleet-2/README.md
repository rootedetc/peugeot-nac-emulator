# data-fleet-2 — run 2: NO-CLAIM (provider never started; witness over-claimed)

**Lane:** `zeron/fleet-data` · **Slot:** 1 (`NAC_QEMU_SLOT_PREF=1`), `NAC_RT_SMP=1`
**Verdict:** `no-claim`. The *shipped app opened* but **no data provider was
involved**, so no populated screen is claimed. The run also exposed two real
defects (one in the harness, one in the witness), both fixed below.

## Command

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_SMP=1 NAC_MMS_MODE=mock \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-fleet-2 --secs 900
```

## What the run produced

| observation | value |
|---|---|
| boot | OK, `NAC_RT_COMBINED_CAROUSEL_READY` |
| tile | `NAC_TILE_APP_LAUNCH tile=media pid=2503 port=5556 bin=/usr/bin/ovip/Media/MediaApp` |
| show | `NAC_TILE_APP_SHOW tile=media via=domain … sltOpenMediaScreen`, `NAC_TILE_APP_SHOW_SENT tile=media` |
| stream | media app connected (`stream_connected: true`) |
| **provider** | **`provider_name_owned: false`, `provider_ready: false`, `provider_calls: 0`** |
| provider log | `tail: can't open '/tmp/nac-mms-mock.log': No such file or directory` |
| captured frame | `01-media-open.png` = **the carousel** (Music/Navigation/Climate/Phone/Applications/Vehicle) |

`summary.json` for this run says `pass: true` at 10712 px. **That verdict is
wrong and is superseded by this file:** the frame is the HMI carousel, not the
Media screen, so the pixel threshold alone was not sufficient evidence.

## Defect 1 (real, fixed): `NAC_MMS_MODE` never reached the guest

`tools/qemu_rt3.py` types only a prefix-whitelisted set of vars as an `export`
preamble; everything else rides the ~1015-byte inline entry env:

```python
DIAG_ENV_PREFIXES = ('NAC_TILE_', 'NAC_RT_TILE_', 'NAC_HOME_', 'NAC_RT_RUNUP_', ...)
```

`NAC_MMS_MODE` matches no prefix, and `hmi-start.sh` never persisted it into
`/tmp/nac-tile-diag.env` (the file the initramfs shell's launcher sources).
The launcher therefore read `off` and returned from `start_media_provider`
before emitting any marker — a silent no-op, which is exactly what the console
shows: the launcher goes `LUC_SET_APP_MARKER` → `APP_LAUNCH` with **no
`NAC_MMS_PROVIDER_*` line**.

**Fix:** the knob is now `NAC_TILE_MMS_MODE` (prefix-carried), persisted by
`hmi-start.sh` into the diag env and exported by the launcher. `NAC_MMS_MODE`
is still accepted as an alias.

## Defect 2 (harness, fixed): the witness could "pass" on the carousel

`finish()` reported success on any media-stream frame above threshold. The
5556 listener holds HMI-derived content before the MediaApp connects, so
10712 px of carousel satisfied it. **Fix:** a populated screen is claimed only
when *all* hold — the app launched, the provider owned the name and reported
READY, the provider actually received ≥1 call, and a frame was captured *after*
the app's own `NAC_RT_STREAM_CONNECTED`. Every failure reason is now explicit
(`provider_never_started`, `provider_started_but_never_called`,
`provider_called_but_no_frame`, `media_app_never_launched`,
`provider_name_busy_real_mms_owns_it`).

## What is *not* claimed

* Media list content: **not proven** — the provider never ran.
* The 10712-px frame: a real shipped carousel render, but not Media content.

## Next discriminating observation

Run 3 with the fixed knob. Expected, in order:
`NAC_MMS_PROVIDER_START` → `NAC_MMS_PROVIDER_READY` (mock owns
`com.contiautomotive.Multimedia`) or `NAC_MMS_PROVIDER_BUSY`, then
`NAC_MMS_MOCK_CALL member=…` lines naming the members the shipped
`MediaAppFrameworkService` actually calls. If no `MOCK_CALL` appears, the app's
`IMediaServices` chain is not reaching the bus at start-up and the next step is
to time the provider relative to app start, not to invent a reply.

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_SMP=1 NAC_TILE_MMS_MODE=mock \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-fleet-3 --secs 900
```

`vehicle_tested=false`, `installable=false`.
