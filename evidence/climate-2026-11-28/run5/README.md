# run5 — NO CLAIM (domain never owned)

Command: `NAC_RT_DLT=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_SEED_RCT_FACTORY=1 sh
tools/qemu_gate.sh python3 -u tools/climate_witness.py --out
evidence/climate-2026-11-28/run5 --secs 900 --luc-unit ovip-sys-veh-climate`

What the run showed
* Guest entry OK (1011 bytes), carousel ready, tile start issued.
* The climate app **registered 24 sensor ids** in one call:
  `407,482,634,641-656,659,718,719,720,741` (`NAC_MOCK_VEHICLE_REGISTER n=24`).
* It then wrote to the sensor plane in a loop: 3535 `NAC_MOCK_VEHICLE_CALL`, of
  which ~3526 were `member=setSignals` answered `NAC_MOCK_VEHICLE_UNHANDLED`
  (the mock dropped them), 7052 log lines in total.
* **No domain ownership**: no `com.ovip.hmi.ClimateHMIService` show call, no
  `NAC_TILE_APP_SHOW`.
* The console probes never ran (the flood starved the guest shell), so the DLT
  and app-log greps produced nothing.
* Captured frame at timeout: 15737 non-black px, bands
  `left=8995 centre=6742 right=0 bottom=12486 top=0`. It is **not** the AC
  screen: the picture is the carousel drawn by the master (the app bridge
  mirrors the current root), and the run never reached the shipped show. The
  `6181`-px signature of run1/2 was an earlier, palette-different mirror.

Verdict: no claim. Nothing here is evidence that the AC screen renders.
