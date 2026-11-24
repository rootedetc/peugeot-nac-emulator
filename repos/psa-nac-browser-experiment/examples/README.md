# Run a function on NAC and log its result on the PC

First complete the [setup](../README.md#set-up), leaving the PC server running
and **NAC tools** open on the unit. From the repository root, run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\examples\run-add-numbers.ps1
```

The PC sends [add-numbers.js](add-numbers.js) to the NAC. The NAC browser runs:

```javascript
function addNumbers(a, b) {
    return a + b;
}

return {
    message: 'Hello from NAC',
    sum: addNumbers(19, 23),
    platform: navigator.platform
};
```

The final `return` passes the result to the command app, which uploads it to the
PC. The PC helper prints it and saves a timestamped `*.value.json` file beside
the normal report in `analysis/browser-evidence/live-reports/`.

Expected console output on the original lab unit (platform may differ):

```text
Result returned by NAC:
{
    "message": "Hello from NAC",
    "sum": 42,
    "platform": "Linux armv7l"
}
Logged on PC: ...\analysis\browser-evidence\live-reports\<timestamp>-<id>.value.json
```

Change the numbers or function in `add-numbers.js` and run the same PC command
again. No app reload or server restart is needed for changes to this probe file.
Use `return` to send values back; `console.log()` on NAC is not forwarded by this
transport. This example only computes a value and reads the browser platform.

# Install the NACL v3 loader into System.Settings

The NAC browser exposes a `System.Settings` native bridge whose `SetValue` /
`Value` / `Save` methods persist key-value pairs to `/tmp/WebBrowser.ini`. The
NACL v3 loader stored in key `'L'` is a self-contained reconnect loop: when the
bootstrap sets the global `H` to a WebSocket host and calls
`eval(System.Settings.Value('L'))`, the loader renders an animated spinner and
keeps retrying the connection every two seconds until the PC server responds.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\examples\run-install-loader.ps1
```

The runner sends [install-loader.js](install-loader.js) as a probe, which calls
`System.Settings.SetValue('L', loaderText)` and `System.Settings.Save()`, then
waits two seconds for the debounced save to settle, and finally runs
[verify-loader.js](verify-loader.js) to read the value back and confirm the
version marker `/* NACL v3 */`.

Expected output on success:

```text
Installing NACL v3 loader into System.Settings[L]...
Written: 990 bytes
Waiting for System.Settings to settle (2 s)...
Verifying...
Status : installed
Version: 3
Length : 990
Preview: /* NACL v3 */(function(){
```

To remove the loader afterwards, run [remove-loader.js](remove-loader.js) as a
probe directly:

```powershell
python scripts/nac_browser_command.py query page-context --operation run-js --source examples/remove-loader.js --wait 30
```

Then wait two seconds and run [verify-loader.js](verify-loader.js) to confirm
`status: missing`.
