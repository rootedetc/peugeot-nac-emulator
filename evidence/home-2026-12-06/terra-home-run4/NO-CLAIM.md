# HOME run4 — no master, no HOME verdict

On 2026-12-06, owner Mac, gated slot 1, `NAC_RT_SMP=1`,
`NAC_RT_STREAM_PARK=0`, with HMI crash instrumentation enabled and
`NAC_RT_STATUSLINE_FORCE=0`. Runtime branch `zeron/orch-home-fidelity-terra`
`2281af6`; packed diagnostic image SHA-256
`1b42dc82ca80bdd5b427486a33c16c40a45834c4f9b248b95879ae86771c167f`.

Both `terra-home-run4` and `terra-home-run4-attempt2` reported
`SIX PREFLIGHT DEADLINE ... no OWNED`; their `summary.json` files record
`no_claim=true`, `tag=no-master`, `open=false`, `home=false` and no HOME
command. No app click or HMI HOME dispatch was tested. The instrumented crash
path and HOME fix are therefore unproven; a new observation requires a
master-owning boot or a discriminating startup correction, not a blind retry.
`vehicle_tested=false`; `installable=false`.
