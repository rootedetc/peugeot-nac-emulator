# run4 — no claim

Aborted by the gate owner: the boot reached the carousel and the LUC session,
then the run sat for 9+ minutes with no `NAC_TILE_*` marker at all. The witness
never issued `start climate`, so nothing about the climate app was observed.

Only `console-exit.log` exists (boot + LUC session). No AC frame, no app log,
no D-Bus result. Do not cite anything from this directory except as an aborted
run.

Cause of the stall for the harness: the launcher was still sent as a foreground
console pipeline (`sh … start climate | tee`), and the app's subshell kept the
console's stdout open, so the guest shell never returned and every queued probe
stayed unexecuted. Fixed afterwards: the launch subshell redirects to
`/dev/null`, its exit report goes to `/tmp/nac-tile-exit.log`, and the witness
starts the launcher in the background with output in `/tmp/nac-tile-start.log`.
