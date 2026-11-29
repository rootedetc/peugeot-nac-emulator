# B4 layout24 — prep notes (run pending a gate slot)

The layout23 finding is fixed: `nac_mock_vehicle.c` `append_struct_clock`
appends one bare `STRUCT "(qyyyyy)"` (u16 year, bytes mon/day/hour/min/sec), the
8 s blocking reply is unchanged, and the reply signature is logged
(`NAC_MOCK_STATUSLINE_CLOCK_SET_REPLY sig=...`). Both guest copies rebuilt,
tests green, payload repacked (commit 43faedc).

Accept for the run: `CLOCK_SET ... ok=1` + `CLOCK_SET_REPLY sig=`,
`DATETIME_STATUS value=1`, `step=status_updated_entry status=1`,
`reconnect_exit ... avail=1 valid=1` (or a `render_tick avail=1`), clock Label
`vis=1` with HH:MM text, legible frame PNG. Otherwise no-claim with the next
discriminating observation.
