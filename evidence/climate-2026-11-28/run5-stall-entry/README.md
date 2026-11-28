# run5 (first attempt) — no claim: guest entry line overflow

The run never reached the guest. `run_visible_emu` reported three times
`serial echo stalled after 1040/1108 bytes`, then gave up: the environment
line typed into the serial shell exceeded its ~1024-byte input buffer.

Cause: the explicit `NAC_MOCK_VEHICLE_SIGNALS=482=1,...,741=11` list (93 bytes)
plus the QML/plugin trace switches. Fix in the harness: the mock now tags every
registered id with its position in the registration call
(`NAC_MOCK_VEHICLE_TAGIDS=1`, 26 bytes) instead of listing ids and values, the
trace switches are off (their output already reaches the DLT capture), and
`NAC_RT_GROUP_PLUGINS` is left to its `internal` default. The witness now warns
before booting when the forwarded env would exceed 900 bytes.

No climate observation was made in this directory.
