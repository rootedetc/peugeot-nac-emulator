# W90 Wave 3F — Media browsing rows (3-vs-7) & live playback / PulseAudio (Slot 5, 2026-12-18)

**Lane:** G5/D5 media · worktree `w90-media-rows-playback` · branch
`rootedetc/w90-media-rows-playback` (base `dev` `2ae82577`).
**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Zero row interposers, zero fake UI, zero
synthetic audio, zero edits to shipped firmware/QML/binary bytes, zero
weakened witness checks, no `git push`. All QEMU ran **Slot 5 only** through
`tools/qemu_gate.sh` (`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5`,
`NAC_PROFILE_DET=1`, `snapshot=on` via the lane default). Rootfs SHA-256
`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d` identical
before/after **both** runs (`rootfs-sha256-before/after-run-{a,b}.txt`); slot 5
lock released and zero Slot 5 QEMU processes after each run.

## Verdict up front (honest no-claim on rows)

**Browsing rows are NOT claimed.** Both gated runs measured the real chain
end to end — shipped `mms` owns `com.contiautomotive.Multimedia`, the shipped
indexer wrote `/var/lib/mms/jukebox.db` from the staged WAV tree, MediaApp
opened a real 1920x720 frame — but MediaApp never left its initial screen in
either run, so no track rows rendered and the 3-vs-7 pixel differential is a
**no-claim**: the only pixel difference between the 3-track and 7-track
captures is 13 pixels of ±1 single-channel antialiasing jitter on text edges
(`differential.json`, `analyze_differential.py`). Live playback reached the
real service and mapped its real D-Bus surface (below), but no playback state
advance and no PulseAudio sink-input could be observed in this lane — the
exact blockers are measured and recorded, not guessed.

## What was run

| | run A (`run-a-3tracks/`) | run B (`run-b-7tracks/`) |
|---|---|---|
| tree staged | primary 3-file tree, `tree_sha256=a6389e2f…` | alt 7-file tree via `NAC_TILE_MEDIA_JBX_SRC=/tmp/nac/assets/media-jukebox-alt`, `tree_sha256=759f34ad…`, `files=7 seen=7 dirs=3` |
| indexed DB | `/var/lib/mms/jukebox.db` 31744 B, sha `0fd1b9db…` | 31744 B, sha `2222d9ea…` (same size; row counts not exported — see limits) |
| input channel | raw-mouse path (tour knob did not reach the app — trap found and fixed, below) | stock focus/activate channel ON (`NAC_MEDIA_ACTIVATE` markers present) |
| click plan | 5 clicks, app-local coords | 6 clicks, both coordinate hypotheses (window vs app-local) |
| result | all captures byte-identical | all captures byte-identical; every activation `result=0` |
| witness | `pass=false` only on the pre-existing fail-closed HOME carousel gate (same as w88); `open=true` pixels=10712 | same |

Exact env: `run-a.sh` / `run-b.sh` (committed next to this README).

## Objective 1 — why no browsing rows (measured diagnosis chain)

1. **w88 re-examination:** all w88 media captures were byte-identical across
   the launch/SOURCES/select moments — the delivered NACI clicks produced no
   redraw. The media stream frame is the composed 1920x720 (cyan bottom line
   spans exactly x=320..1599); the SOURCES label sits at composed
   x=1406..1569, y=655..681.
2. **Input path (code + run A app log):** app-stream NACI bursts are delivered
   as raw `QWindowSystemInterface::handleMouseEvent` to the Qt focus window.
   The shipped `BaseScreen` consumes raw window mouse input by design; the
   vehicle drives app screens through the stock focus/activate channel
   (`BaseScreen::setFocusIndex` / `BaseButton::activate`). The bridge only
   completed that channel for the HMI carousel and (opt-in) Settings — MediaApp
   had none. Run A's exported `app-logs/media.log` proves the mechanical
   delivery: `NAC_RT_NACI_RX`, then `NAC_RT_INJECT type=0/1/2 … win=0xcd7210
   via=focus vis=1 exp=1` for every click — real events into a real visible,
   exposed window, and still no redraw.
3. **Harness support added (clean, opt-in, no interposer):**
   - `NAC_RT_MEDIA_TOUR=1` (`NAC_RT_APP_UNIT=media`): the bridge completes each
     delivered release through the **stock UiKit `BaseButton::activate()`** on
     the item under the point (same `childAt` walk the proven Settings tour
     uses), GUI thread only, logging `NAC_MEDIA_ACTIVATE x= y= result=`.
     Knob off = byte-identical raw-mouse path. Plumbing: `qemu_rt3.py` forward
     list (`MEDIA_TOUR`), `nac-tile-apps.sh` launch env, and — the trap run A
     exposed — the persisted switch list `nac-tile-diag-env.sh` (writer +
     loader), without which the tile router reads the knob as unset and passes
     `0` to the app (run A measured exactly that: raw `NAC_RT_INJECT` lines, no
     `NAC_MEDIA_ACTIVATE`).
   - Witness: `SIX_MEDIA_CLICKS` data-driven browse click plan (stage 14,
     per-click capture + `media-clicks.json` with frame sha256/nonblack/
     sequence) and `SIX_MEDIA_PLAYBACK` probe stage (15 →
     `media-playback.json`).
   - Fixture: `media_jukebox_fixture.py` extended to 7 tracks (first 3
     byte-identical — a 3-file build reproduces the committed
     `tree_sha256=a6389e2f…` exactly); `prepare_rt.py` packs a second tree at
     `assets/media-jukebox-alt` when `NAC_MEDIA_JBX_ALT_FILES` is set, so one
     initrd runs both A/B legs.
4. **Run B (tour actually on):** `NAC_MEDIA_ACTIVATE` present for all six
   clicks, raw `NAC_RT_INJECT` gone — the channel works mechanically. But
   **every activation returned `result=0`** (no `BaseButton` under the point)
   and the passive hit probe (`NAC_RT_HIT_PROBE=1`) found only a depth-2 plain
   `QQuickItem` (nameless, visible, enabled) at **every** tested point in
   **both** coordinate hypotheses (window-composed 1487/1264/960 and
   app-local 1167/944/640). No redraw followed any click; MediaApp's own log
   still contains **zero** `NAC_CAS_SEED` lines (no browse request ever
   reached the in-process reader). The focus window the bridge injects into
   does not expose the media screen's button hierarchy at any tested point —
   the next discriminator is *which* window/scene the media UI actually
   renders into (multi-window focus vs. the injected window), not the fixture
   or the DB.
5. **Differential:** `analyze_differential.py` → `differential.json`. Every
   capture pair (open, all clicks, home) differs by exactly 13 pixels, all
   ±1 in one channel on text antialiasing edges (localized list in the report)
   — rendering jitter between two boots, not content. **No row band
   differential exists to claim.**

## Objective 2 — live playback + PulseAudio (real surface, honest blockers)

`emulator-rt/guest/nac-media-playback.sh` (opt-in, run on demand by the
witness) made real `dbus-send` calls against the **shipped mms**:

- `OWNER name=com.contiautomotive.Multimedia owned=1` — real mms owns the bus;
  `OWNER …AudioManager owned=0` — **no AudioManager in this lane**.
- `Manager.ListDevices int32:0` → real reply: struct `{"", "jukebox",
  "plug:default", "", int32 513, uint32 2222194}` — the jukebox device is
  listed by the real service in both runs.
- Signature discrimination, measured from the daemon's own errors:
  `GetPlaybackStatus`/`Play`/`Stop` expect **`(si)`** (`(s)` is rejected with
  "expected type `(si)'"); with `(si)` and device `"jukebox"` the **service**
  replies `com.contiautomotive.Multimedia.Error.InvalidArgument` — the
  signature is right, the device-id **value** is not (the SDevice first string
  is empty in this lane, so the id the app would pass is unresolved).
  `GetPosition (s)` is signature-accepted and the service answers
  `…_mms_5ferror.Code36: InvalidState` — a real state answer: nothing playing.
- Introspection captured (real interface list incl. `…Multimedia.Bookmark`,
  `…Multimedia.Smartapps`; the XML is longer than the 100-line bound, see
  limits).
- **PulseAudio blocker (measured):** no native socket at
  `/var/run/pulse/native`, `/run/pulse/native`, `/tmp/pulse-native` or
  `$XDG_RUNTIME_DIR/pulse/native`; `pactl` absent from the rootfs; no
  pulse/audio process in `/proc`. The diagnostic rt lane runs **no PulseAudio
  daemon**, so sink-input activity cannot be observed here. The stock null
  sink itself is verified in the separate stock lane
  (`tests/test_stock_audio_null.py`, `NAC_STOCK_AUDIO_NULL_READY … sink=null`).
  **No playback state advancement and no sink-input is claimed.**

## Limits (stated, not hidden)

- Row counts inside the indexed DBs were not exported (the
  `NAC_TILE_MEDIA_DB_EXPORT` transport was not armed); both DBs are 31744 B
  with different sha256 — same size does not prove same row count, and no row
  count is claimed either way.
- The packed `libNacCasSeed.so` on this branch (base `dev`) predates the w88
  branch's effective-path/redirect marker enhancement, so this lane's
  `open_done` lines omit `effective=`/`redirect=` and the witness records
  `redirect_ambiguous=true`. `NAC_RT_CAS_SEED_DB` was unset everywhere; no
  redirection knob existed in the packed observer.
- The introspect reply was bounded at 100 lines; the `Manager`/`Playback`
  interface XML beyond that bound is in the guest console only partially.
- HOME stayed fail-closed in both runs (pre-existing six-tile carousel/UserOn
  gate issue, separate lane) — recorded, not claimed.
- The 13-pixel A/B difference is antialiasing jitter, characterized pixel by
  pixel in the report; it is not evidence of anything content-related.

## Reproduce

```sh
sh evidence/w90-media-rows-playback-2026-12-18-slot5/run-a.sh   # 3 tracks
sh evidence/w90-media-rows-playback-2026-12-18-slot5/run-b.sh   # 7 tracks
python3 evidence/w90-media-rows-playback-2026-12-18-slot5/analyze_differential.py
NAC_ASSETS=/Users/marko/Documents/peugeot python3 -m unittest \
  tests.test_media_wave3f tests.test_media_open_trigger tests.test_media_stockwriter \
  tests.test_mms_live_jukebox tests.test_mms_provider_contract \
  tests.test_mms_service_optin tests.test_stock_audio_null tests.test_media_cas_fixture \
  tests.test_media_db_transport
```

Payload: full `prepare_rt.py` build (no `NAC_RT_MINIMAL`, so the packed bridge
carries the new channel) with `NAC_MEDIA_JBX_ALT_FILES=7`; unrelated tracked
binary churn from the build was reverted and `rt.cpio.gz` repacked from the
reverted tree, so the booted payload equals the committed tree plus this
change (packed bridge sha256 `b2675d62…`, contains `NAC_MEDIA_ACTIVATE`).
