# W72 — NSM lifecycle guard and native carousel boundary

Offline-only review and regression work. No QEMU run, firmware/QML/binary
changes, render claim, or vehicle test. `vehicle_tested=false`,
`installable=false`, `installability_verified=false`, `snapshot=on`.

## NSM setter failure

`/tmp/w71-p0-slot3-settings/console.log` lines 1252–1255 show the stock
overlay reading `GetNodeState` as `(2, 1)` and then unconditionally calling
`SetApplicationMode(4)`, whose reply is `int32 4`; the script treats anything
other than status `1` as failure, emits `NAC_STOCK_NSM_STOP=unconfirmed`, and
never attempts the node transitions. The reply is an NSM status, not the
requested mode echoed back. `NsmApplicationMode_e::Normal` is value `4`
(`notes/REAL-APPS.md`, NSM enum section), and prior NSM observations in that
note show the current mode already at `4`; the most likely cause is therefore
an unnecessary repeat setter. The W71 console does not read the mode in that
same boot, so it cannot establish that this exact invocation was idempotent.
The setter response is unambiguously non-success (`int32 1` is the accepted
status in this script), which is sufficient to explain why it stopped before
the node transitions.

`stock-home.sh` now reads and validates `GetApplicationMode` before the node
state, requests Normal only when the current mode differs, and verifies that
mode after a setter. It then retains the guarded BaseRunning(2) →
LucRunning(3) → FullyRunning(4) → FullyOperational(5) progression, checking
the predecessor and the final state. Both read and set reply logs collapse
line breaks to keep `NAC_STOCK_NSM` markers on one console line.

## Carousel visibility boundary

`hmi-start.sh`'s optional `nsm_drive` and `services.d/97-luc-drive.sh` issue
the same unverified unconditional application-mode setter; they do not
establish a `UserOn` or runup transition. `services.d/15-app-services.sh` and
the native broker path provide the stock internal-app registration / LUC
broker sequence. `RE-LUC-CHAIN-2026-11-26.md` documents the genuine NSM/NSC
LUC protocol and state transitions. `SIX-TILE-SHOW-PATHS.md` documents app
selection after the carousel is available, not a public method to enter the
carousel. W68/W70 findings distinguish internal `UserOn`, runup completion,
and the stock vehicle command path; no public D-Bus/session operation is
verified to set the internal UserOn state or the runup marker. Do not write
that marker or call the diagnostic `nac_hmi_trace.h` carousel test hooks.

The only supported visibility path retained here is the real broker
registration, runup handshake and `/dev/vuc_key` vehicle HOME frame already
implemented in the overlay. `HMI_2115` visibility remains unverified on this
native lane; no host render or direct synthetic show was added.
