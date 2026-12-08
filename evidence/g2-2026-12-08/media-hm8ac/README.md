# media-hm8ac — G2 media OPEN + HOME attempt (2026-12-08)

**Lane:** `zeron/fleet-media-home-evidence` (isolated worktree; no main edits).
**Source run dir:** `/tmp/g2-media-hm8ac`
**Original run commit:** `8ac6854158981dfa3abc4b3d0017a9915ff59156`
(recorded in `env-pin`/`env-commit.txt`: worktree `fleet-home-mailbox-ascii`,
main tip, clean).
**Command:** `sh tools/qemu_gate.sh python3 -u tools/g2_combined.py --tile media
--evidence /tmp/g2-media-hm8ac`
**Status:** OPEN green per the witness; **HOME no-claim**.
**Safety:** `vehicle_tested=false`, `installable=false`. No host-generated UI.

## Verdict (`g2-verdicts.json`, `tag=final`, finished `2026-12-08T21:05:15`)

- `tile=media`, `verdict=no-claim`, `g2_pass=false`, `separate=false`
- `open=true`, `open_reasons=[]`
- `home=false`, `home_proof="fail-closed"`,
  `home_reasons=["verify blocks=0 (must be 1)"]`
- `sent_commands=8`

### OPEN

- media stream frame, 1920x720, `sequence=1`
- `open_png_sha256=9051839f74994671bb010197f65bc2af43bc40cc2c1658fed3ace92bc69886f4`
  is the sha256 of the **raw RGB** payload (re-derived from the excluded PPM:
  `sha256(PPM payload) = 9051839f…`); the retained PNG file itself is
  `99b18f46…`.
- non-black pixels = **10,712** of 1,382,400 (0.77 %); carousel region
  320–1600 = 8,036. That clears the OPEN threshold (2,000) but is far below
  the carousel threshold (100,000).

### HOME

Record blocks: **BASELINE=1, DISPATCH=1, VERIFY=0**.

- One dispatch accepted: `NAC_TILE_HOME_CMD sent=1 command=36
  client=HMIInternalApplication reply=ok`, `inject_count=1`,
  `witness_dispatches=1`, spec
  `dest=org.ovip.uifwk path=/Public/Broker
  method=sltForceInputNotification` (the shipped clientbroker force-input
  surface; the stock guest command, not a synthetic UI).
- No crash: `crash_lines_console=0`, `crash_lines_since_dispatch=0`.
- Fresh frame: `fresh=true`, `nonblack=466755`, `carousel_nonblack=130864`
  (threshold 100,000). Both numbers reproduce exactly from the retained
  `01-media-home.png`.
- **No-claim reason:** the VERIFY block never came back (only its echoed
  command text appears in the console), so `show_count`/`show_delta` are
  `null` and there is no counted new carousel `requestShow`. The fresh image
  alone is not sufficient. `baseline=1 dispatch=1 verify=0` → fail closed,
  no-claim.

## PNG review (from the original PNG bytes)

Method: decoded both PNGs at native 1920×720 with PIL and measured exact
non-black counts, bounding boxes, colour buckets and a 96×36 luminance map.
This is a pixel-content review, not a claim of visual correctness; the board
owns the G2 PNG-review verdict.

- **`01-media-open.png`** (17,501 B): almost entirely black. 10,712 non-black
  px; bbox `(0,184)-(1280,682)`; non-black content is dominated by blue
  `(0,128,192)` and light-gray `(192,192,192)` text/graphics fragments. The
  coarse map shows two thin text bands (mid-left around y≈520 and a lower
  band near y≈660–680) plus a few small marks; no app chrome or imagery fills
  the frame. Honest reading: a real media-stream frame, but a sparse/partly
  drawn screen — “rendered and not black above threshold”, not a rich media
  UI.
- **`01-media-home.png`** (256,606 B): dark screen with substantial UI.
  466,755 non-black px; bbox full width, y 0–622. Visible structure: a left
  sidebar column of text rows, a right-edge vertical strip, a top label row,
  and central menu text groups. Dominant non-black colour is dark navy
  `(0,0,64)` with gray text and cyan accents. Honest reading: the
  carousel/HOME screen, delivered after the HOME dispatch; it is a different
  frame from the open capture.

## Retained / excluded artifacts

Retained with original bytes (hashes in `HASHES.sha256`):

| file | bytes | sha256 |
|---|---|---|
| `01-media-open.png` | 17,501 | `99b18f46a3ed14b19160b8b73577f8d4e8b271e5aff459a33eb6bf56c2ef6c15` |
| `01-media-home.png` | 256,606 | `d511dd94fdc2210f7c47671d485dd4e16b467c950649744c4bc7743461a46cea` |
| `g2-verdicts.json` | 2,568 | `5ba2e2784816e1487ca50e903b90cda44cc27ce935e6af2a865c52a7e593ede9` |
| `env-commit.txt` | 1,273 | `efc70c236a1809b03c564d95e25869e3c3876ca3ebf6de3ebb59115289e724f5` |
| `console-final.log` | 66,970 | `f9673a62b517e2fa877685f3379eaf4ed077c49ed8437644c72eeeb29b9580bc` |

Excluded: `01-media-open.ppm` (4,147,216 B,
`aa4d2d487ad50de20aebab85ed75bb26a20a17ecea5ebd5fb6fd9032b1713e66`) — the
raw RGB capture. It is losslessly reproducible by decoding the retained PNG,
whose payload hashes to the JSON's `open_png_sha256` (`9051839f…`).

Note: `g2-verdicts.json` is preserved byte-for-byte and still contains the
original absolute `/private/tmp/g2-media-hm8ac/...` paths.

## Relation to the board

`notes/STATUS-2026-12-08.md` carries forward: *“No witness-level G2/HOME claim
yet”*. This evidence is consistent with that: media OPEN is green at witness
level, but HOME remains no-claim because no VERIFY records (hence no counted
`requestShow`) were obtained. It does not promote G2/D3 and does not change
the board. No merging, no board edits, no QEMU or build was performed while
curating this directory.
