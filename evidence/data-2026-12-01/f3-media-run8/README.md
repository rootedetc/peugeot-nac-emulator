# data-2026-12-01 / f3-media-run8 — provider OWNED + READY; the app never calls it

**Lane:** `f3-media-b9` · **Slot:** 1 (`NAC_QEMU_SLOT_PREF=1`) · `NAC_RT_STREAM_PARK=0`
**Verdict:** **partial** — the provider half of the acceptance criterion is met and
proven; the "≥1 call logged" half is a measured **negative**, and its cause is
identified.

Acceptance was: *provider owned + READY + ≥1 call logged, or a precise no-claim
naming the broken hand-off.*

| requirement | result | evidence |
|---|---|---|
| provider owned | **YES** | `NAC_MMS_PROVIDER_READY secs=0` + `NameHasOwner → boolean true` |
| provider READY | **YES** | same two lines |
| ≥1 call from the shipped chain | **NO — 0 calls** | `svc=com.contiautomotive.Multimedia` count = 0 |

## 1. The recipient half is proven (console, verbatim)

```
NAC_DIAG_EXPORT_OK_NAC_TILE_MMS_MODE=mock
NAC_MMS_PROVIDER_ENV mode=mock alias=unset diagenv=present
NAC_MMS_PROVIDER_START pid=4624 mode=mock
NAC_MMS_PROVIDER_READY name=com.contiautomotive.Multimedia secs=0
NAC_TILE_APP_LAUNCH tile=media pid=4630 port=5556 bin=/usr/bin/ovip/Media/MediaApp
```

Ownership is confirmed independently of the launcher's own log grep, on the bus:

```
NAC_MMS_DIAG
method return sender=org.freedesktop.DBus -> dest=:1.155 reply_serial=2
   boolean true
```

i.e. `dbus-send … org.freedesktop.DBus.NameHasOwner
string:com.contiautomotive.Multimedia` → **true**. The stand-in provider really
owns the name the shipped Media chain targets.

This is the first run where the host's `NAC_TILE_MMS_MODE=mock` reached the
provider. It did so only after `64c38aa` (forward the knob — it was in neither of
`qemu_rt3.py`'s two literal passthrough lists, so it never left the host).

## 2. The sender half is absent: the app never asks

Zero calls to the provider were ever made, measured two ways:

* the provider's own `NAC_MMS_MOCK_CALL member=…` log: **empty**
  (`provider-calls-guest-exit.txt`, `provider_members: []`, `provider_calls: 0`);
* the app's outbound D-Bus services, complete list from the console:

```
svc=com.contiautomotive.Bluetooth.MgrService
svc=org.freedesktop.DBus
svc=org.ovip.uifwk
```

`com.contiautomotive.Multimedia` is **not** among them.

So this is not a provider-side fault and not a name-ownership race. The shipped
`MediaApp` starts, registers its broker session and renders (GLDIAG
`swap#0`/`swap#1`, renderer `Gallium 0.4 on softpipe`), but it never opens an
`IMediaServices` conversation with the content provider.

## 3. Why the app does not ask (what is *shown* vs *inferred*)

Shown: the app's service-call set contains only DBus / uifwk / Bluetooth; no
MediaApp→Multimedia traffic at all.

Inferred (NOT claimed): the app populates its list from in-process CAS
(`MMS_DB_*` in `libAfwMediaAppFrameworkService.so` / `libcas-mms.so`, per
`notes/STATUS-2026-11-29.md` §1), so it may only consult `IMediaServices` on a
source/playback path that this boot never entered — e.g. it needs a device /
source selected first. That is a hypothesis for the next observation, not a
result: this run did not observe the app deciding anything.

## 4. Frame note (explicitly not a pass)

The witness captured `10712` non-black pixels but `stream_connected: false`, so
that frame is the HMI/carousel, **not** Media content. The fail-closed verdict
correctly refused it. No Media screen pixels are claimed.

## 5. Two witness defects this run exposed (both fixed here)

* `provider_name_owned: false` was a **false negative** — ownership was inferred
  from `NAC_MMS_MOCK_NAME_OWNED` on the *console*, but that marker goes to
  `/tmp/nac-mms-mock.log`; the launcher greps it and then prints
  `NAC_MMS_PROVIDER_READY`. READY is itself proof of ownership. Fixed in
  `a1b1e92`.
* The tile-start command queued at the carousel did not land (the extra.cmd /
  `NAC_MOCK_*` tick collision seen in run3/run5). The provider lines above come
  from a manual retry (`NAC_MMS_RUN8_QUEUED`), which is why they appear after
  the app had already launched.

## 6. What is NOT claimed

* Any Media track row, list entry or art. `provider_calls: 0`.
* That a D-Bus mock could populate the track list: the track list is in-process
  CAS, so at most this can prove the **source row** and the **playback
  members** — never the rows themselves.
* `vehicle_tested=false`, `installable=false`.

## Next command / next observation

The next discriminating observation is on the **app** side, not the provider:

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 NAC_TILE_MMS_MODE=mock \
NAC_TILE_DBUS_TRACE=1 \
  sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
  --out evidence/data-2026-12-01/f3-media-run9 --secs 900
```

Read: does `svc=com.contiautomotive.Multimedia` appear at all once the app is
driven past its source list (e.g. a device/USB row press)? If it still never
appears, the shipped app does not use `IMediaServices` for this screen and the
provider work is finished at "owned, unused".

## Evidence

```
console.log                 full console (all quotes above)
summary.json                fail-closed summary
provider-calls-guest-exit.txt
app-dbus-guest-exit.txt
srcprobe-guest-exit.txt
```
