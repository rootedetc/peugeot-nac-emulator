# Reference

## Command reference

Run these from the repository root while the app and server are active:

```powershell
python scripts/nac_browser_command.py query capabilities --wait 30
python scripts/nac_browser_command.py query bridges --wait 30
python scripts/nac_browser_command.py query inspect-bridge --bridge Testing --wait 30
python scripts/nac_browser_command.py query export-js --wait 30
python scripts/nac_browser_command.py status <request-id>
```

`inspect-bridge` lists enumerable member names; it does not call those members.
The device-info collector calls `GetCarBrand`, `GetHardwareRelease` and
`GetSoftwareRelease` on Device or System. The bridges/capabilities collectors
also include device information. `export-js` attempts fixed factory-file reads
and captures Navigation wrapper source; success is not guaranteed. Later live
tests saw factory `file:` XHR fail even though bridge access worked. Inspect
the report for per-operation errors, including after a successful transport save.

JavaScript/CSS and reload commands use the existing `page-context` envelope:

```powershell
python scripts/nac_browser_command.py query page-context --operation run-js --source examples/context.js --wait 30
python scripts/nac_browser_command.py query page-context --operation apply-css --source examples/readable.css --wait 30
python scripts/nac_browser_command.py query page-context --operation remove-css --wait 30
python scripts/nac_browser_command.py query page-context --operation reload-app --wait 30
python scripts/nac_browser_command.py query page-context --wait 30
```

JS runs as `new Function('probe', source)` in the main document.
`probe.context()` returns browser page metadata and `probe.members(name)` lists
bridge members without invoking them. Other page globals are accessible. Results
must be JSON-serializable; async callbacks are not automatically collected. Keep
probes short: a synchronous loop cannot be interrupted through this channel.
Native bridge calls can change device state and need review appropriate to the
experiment. CSS replaces one removable style node; `url()`/`@import` syntax is
rejected by a basic check.

| Limit | Value |
| --- | --- |
| JS/CSS source | 2,048 UTF-8 bytes |
| Encoded command | 4,096 bytes |
| App source delivery | 65,536 UTF-8 bytes |
| Ordinary report | 128 KiB |
| Source-export transfer | 4 MiB |
| Serialized probe reply | 60,000 characters |
| Default command lifetime | 60 seconds (`--ttl` up to 120) |
| CLI wait | `--wait` up to 60 seconds |

## Files, results and troubleshooting

The CLI uses only local files. It writes
`analysis/browser-evidence/command-queue/<id>.pending.json`; the server changes
this to `.dispatched.json` when the NAC polls, then writes `.result.json` after
saving the reply. Invalid/stale commands become `.rejected.json`. Queue requests
from before the current server session are rejected. With a custom directory,
the CLI's global `--queue PATH` (before `query`/`status`) must match the server's
`-CommandDirectory PATH`.

Reports are saved under `analysis/browser-evidence/live-reports/`; successful
exports add a timestamped `*-sources/` directory. `latest.txt` is overwritten,
while timestamped reports remain. These generated directories are Git-ignored
because reports, arbitrary probe sources and factory exports can contain private
or proprietary content. Record firmware/version, source and result for your own
experiments before sharing findings.

- **Access denied on listener start:** use an elevated PowerShell terminal, or
  reserve the exact prefix as described below.
- **Address conflict / queue lock failure:** stop the other server using the
  same prefix or queue. Locks are per queue in `%TEMP%/NacBrowserCommandLocks`;
  the OS releases the exclusive file handle when the process exits.
- **Blank app / no connection:** check PC IP, network, firewall, exact bootstrap,
  prefix and NAC peer address. The bootstrap has no retry UI; a fresh browser
  page may be necessary after fixing the server.
- **Queries remain pending:** verify the command app is loaded, then tap Reload
  app, particularly after a server restart (which changes the token).
- **Dispatched but no result:** execution status is unknown. Inspect reports
  before retrying; there are no automatic command retries. Late replies may save.

CLI exit codes: `0` queued/result/status; `1` input/I/O error; `2` rejected or
expired while waiting; `3` wait ended; `4` probe failed or reply did not match.
The `status` subcommand returns `0` when it prints status, so also read its state.

## Host checks

Optional developer tools: Node.js for the browser mock, Python and Windows
PowerShell for queue/report checks. No NAC, listener or diagnostic write is used:

```powershell
node --check analysis/browser-probe/websocket-command-app.js
node scripts/test_browser_command_client.js
python scripts/test_browser_command_cli.py
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/test_browser_command_server.ps1
```

The tests retain synthetic output under ignored
`analysis/browser-evidence/host-tests/`. These checks cover mocked browser
execution, queue/status handling and fragmented report processing; they do not
prove firewall/HTTP.sys setup or compatibility with another device.
