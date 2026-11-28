# run6 — NO CLAIM (900 s budget exhausted, no app frames)

Command: same as run5 (clean entry after the harness fix).

What the run showed
* Guest entry confirmed at **996 bytes** (the entry-line cap is ~1024; run5's
  first attempt died at 1108, run6's first attempt at 1038 before the trim).
* Carousel ready, tile start issued (`CLIMATE_START_BG`).
* `NAC_MOCK_VEHICLE_REGISTER n=24 ids=407,482,634,641,642,643,644,645,646,
  647,648,649,650,651,652,653,654,655,656,659,718,719,720,741` — the full
  climate registration list, captured per registration (main 3399e24).
* **No `NAC_MOCK_VEHICLE_SET` lines**: `NAC_MOCK_VEHICLE_VERBOSE=0` was set to
  stop run5's flood, and the setSignals log line is verbose-gated, so the new
  real setSignals handler (mock now stores the (id,value,bytes) entry instead of
  dropping it) ran without being observable. Unproven, not disproven.
* **No stream frames at all** (0x0 at timeout): the climate port never got a
  frame, so the app's bridge did not stream in this run.
* **No domain ownership**: no `com.ovip.hmi.ClimateHMIService`, no
  `NAC_TILE_APP_SHOW`.
* The console probes still did not run (no `NAC_TILE_*` marker and no grep
  output after `CLIMATE_START_BG`; the guest keeps printing `REGREPLY_TICK`).

Verdict: no claim. Blocked questions for the morning: why the guest shell stops
consuming `extra.cmd` after the tile start, and why the app did not stream.
