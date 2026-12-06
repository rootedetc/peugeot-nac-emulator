# Settings acceptance run2 — NO-CLAIM: the W1 broker pre-registration breaks SettingsApp

**Lane:** `zeron/orch-app-settings` · **Run:** one gated settings-only boot,
2026-12-06, gate slot 1 · **Branch:** `fe4c926`
**Honesty:** `vehicle_tested=false`, `installable=false`.
`snapshot=on`; rootfs base sha256 unchanged before/after
(`6c83c8b1…56387d`, `rootfs-sha256-before.txt` / `-after.txt`).

## Why this run

Run1 (`../orch-app-settings-run1/VERDICT.md`) opened Settings and seeded the
PCL profile names, but HOME stopped at `NAC_HOME_TRACE broker_entry` (no
`force_input`, no `trigger_filters`), i.e. the documented
`BrokerDescriptor+0x20` precondition of `ClientBroker::sltForceInputNotification`.
The controlled difference from the Apps HOME run that did reach
`trigger_command` (`orch-home12-run2`) is the stock W1 foreground broker
registration, which the witness enables only when `apps` is selected. This run
enabled `NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1` and changed nothing else except
the settled-frame observation (`SIX_OPEN_SETTLE=20`).

## Result — NO-CLAIM, and the discriminator is rejected

The W1 sequence ran against the real master:

```
NAC_W1_BROKER_MASTER_READY wait=0s
NAC_W1_BROKER_CALL method=allocateBroker args=V:s:HMIInternalApplication
NAC_W1_BROKER_CALL method=sltStartSession args=V:s:HMIInternalApplication s:HmiSessionState s:HmiSessionState b:1
NAC_W1_BROKER_CALL method=sltInitializationDone args=V:s:HMIInternalApplication
NAC_W1_BROKER_CALL method=setHMIInternalAppId args=V:s:HMIInternalApplication
NAC_W1_BROKER_CALL method=sltLUCEnable args=
NAC_W1_BROKER_CALL method=sltAlive args=V:s:HMIInternalApplication s:HmiSessionState
NAC_W1_BROKER_CALL method=sltMainScreenActive args=V:s:HMIInternalApplication s:HmiSessionState
NAC_W1_HMIAFWK_NODE com=0 internalapp=0 settings=0
NAC_W1_HMIAFWK_PENDING stage=after-sequence
NAC_W1_ONCE_SKIP_BACKGROUND
```

The master was owned (`NAC_MASTER_WAIT owned=1 wait=26s attempt=1
pid=1107`), the carousel was real (`00-carousel.png`, nonblack 466755), the
tile router clicked Settings (`app_launch=True`), but **SettingsApp never
produced a frame**:

```
NAC_TILE_APP_LAUNCH tile=settings pid=2920 port=5558 bin=/usr/bin/ovip/Settings/SettingsApp
NAC_TILE_APP_EXIT tile=settings rc=139 secs=301
SIX settings APP TIMEOUT pixels=0
SIX settings retry #1            # tile retry, not a boot retry
SIX RUN SUMMARY ... app_launch=True swap=False stream_connected=True pixels=0 ... open=False
```

The app's own tail shows it got as far as its broker registration and then
died:

```
... clientbroker method=allocateBroker
... clientbroker method=sltStartSession
... clientbroker method=sltInitializationDone
... clientbroker method=sltApplicationIdAvailable
... clientbroker method=sltMainScreenActive
Segmentation fault
```

No `NAC_RT_CRASH` PC/LR was printed (the app's own backtracer vs. the crash
reporter ordering is unresolved here), and no HOME command was sent because
the app never opened.

**Conclusion:** pre-registering `HMIInternalApplication` before SettingsApp
starts is not a valid way to satisfy the broker descriptor for this tile; it
breaks the shipped app before its first GL swap. This configuration must not
be retried as-is. The run1 settings open frame and PCL data evidence remain the
accepted Settings result; HOME remains no-claim.

## Next discriminator (not run here)

1. **Which ClientId owns an input-notification-capable `BrokerDescriptor` in
   the Settings session.** Instrument `ClientBroker::sltForceInputNotification`
   to print the requested id, the resolved descriptor pointer and its `+0x20`
   state (and the ids present in the client map), then send the command with
   exactly that id. Do not pre-create a conflicting session.
2. **Or bypass the broker precondition with the car's real ingress:** load
   `ntw.ko` before the master so `/dev/vuc_key` is a character device and
   `vuc_key_fds>=1`, then write the faithful five-byte frame `0f 01 24 05 01`
   (the spec-home-c next step). The counted `requestShow` delta remains the
   only pass rule.
3. **Visible profile-name check (independent):** one run with run1's exact
   config plus `SIX_OPEN_SETTLE` only, to capture a settled Settings frame and
   read the profile label. The data write/readback through PCL is already
   proven; only the rendered text is open.

**Not claimed:** settings frame in this run, HOME, profile-name pixels,
HMI crash site.
