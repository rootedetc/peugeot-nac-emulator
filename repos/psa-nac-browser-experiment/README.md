# NAC browser experiment starter

A small starting point for experimenting with the browser in a Continental NAC
infotainment unit. Load your own JavaScript UI from a Windows PC, inspect exposed
native bridges, save reports, and run short JavaScript/CSS probes from the PC.
The original lab used firmware **42.01.72.32_NAC-r0**, hardware **0x550314**;
compatibility with other versions needs checking. This provides browser access,
not an established shell or native code execution route.

The NAC loads a tiny startup page through its diagnostic `URL_PSA` setting.
That page connects to the PC over WebSocket and runs the supplied app. The app
then polls the PC for commands and sends results back. The PC must stay running.

See the [flow diagrams](docs/FLOW.md) for the components and command sequence.

## What you need

- A NAC (this experiment was tested on a Wave 4 unit)
- A diagnostic tool/interface that can read, change and restore **URL_PSA** in
  **Zone 0110 / Calibration_Fct_INTERNET**. (for example PyPSADiag)
- A PC with Windows PowerShell or Python and permission to start a listener.
  Python 3.10+ is needed for PC commands; no Python packages are required.
- Network connectivity between NAC and PC. The bootstrap URL has the PC address
  embedded as `0xc0a86403` (`192.168.100.3`); You need the IP address in hex format, 
  otherwise it won't fit into the 100-byte `URL_PSA` field.

## Why do we need this trickery? Why can't we just load a page from the PC?

The NAC's browser is locked down. It allows only a few whitelisted protocols: `https, data, ws, wss, tel, geo, file, about`. It does not allow ordinary HTTP loading, it tries to upgrade it to HTTPS, but it only trusts PSA's own certificate. So loading a a page from a https server other than PSA's own is blocked. The workaround is to use a `data:` page that opens a WebSocket to the PC, which is allowed. The app is then delivered over that WebSocket connection.

## Set up

### 1. Prepare the network and PC server

Put the PC and NAC on the same network.
Allow inbound TCP **80** from the NAC through the firewall, if necessary.

**Windows — PowerShell server (HTTP.sys)**

Open **PowerShell as administrator**, change to this repository, and run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\analysis\browser-probe\http-sys-websocket-command-server.ps1
```

The execution-policy flag applies only to this process.

**Windows — Python server (HTTP.sys)**

`analysis/browser-probe/websocket_command_server.py` is a standard-library-only
equivalent (Python 3.8+). On Windows it defaults to the same HTTP.sys backend,
so the URL reservation from the PowerShell server also covers it. If the
reservation does not yet exist, run the PS1 `Reserve` action once from an
elevated shell:

```powershell
.\analysis\browser-probe\http-sys-websocket-command-server.ps1 -Action Reserve
```

Then start the Python server (no elevation needed):

```
python analysis\browser-probe\websocket_command_server.py
```

**Linux / macOS — Python server (TCP socket)**

On non-Windows systems the Python server uses a plain TCP socket. Port 80
requires root or a one-time capability grant:

```bash
# Option A — run as root
sudo python3 analysis/browser-probe/websocket_command_server.py

# Option B — grant the capability once, then run as your user
sudo setcap 'cap_net_bind_service=+ep' "$(readlink -f "$(command -v python3)")"
python3 analysis/browser-probe/websocket_command_server.py
```

Wait for `LISTENING`. Keep this terminal open.

### 2. Set the NAC startup URL

The NAC startup url is stored in **Zone 0110 / Calibration_Fct_INTERNET / URL_PSA**. It is a 100-byte ASCII string padded with spaces to fill the field.

Back up the original calibration and exact startup value.

```text
file:///usr/share/brw/local/index.html
```

Using your diagnostic tool, change **URL_PSA** to this single line:

```text
data:text/html,<body onclick=new WebSocket('ws://0xc0a86403/a').onmessage=function(e){eval(e.data)}>
```

It is exactly **100 ASCII bytes**. Replace `0xc0a86403` with your PC's IP in
hexadecimal if it differs from `192.168.100.3` — every IPv4 hex address
is the same length so the byte count stays at 100. Do not add a newline, spaces
or percent-encoding to the value.

If tapping the screen does nothing (some units do not synthesize a click event
on an empty body), use this `onload` alternative instead — it fires immediately
on page load without any interaction (but requires the server to be running when the page loads):

```text
data:text/html,<body onload=new(WebSocket)('ws://0xc0a86403/a').onmessage=function(e){eval(e.data)}>
```

This is also **100 ASCII bytes**. Replace `0xc0a86403` the same way. If the
server is not running when the page loads, a fresh browser page is needed to
retry. So basically, you need to reboot the NAC to take effect.

![PyPSADiag showing URL_PSA set to the WebSocket bootstrap](img/pypsadiag.jpg)

### 3. Open the app and check a result

Open the browser page through **Connected Apps**. This requires a unit restart for the first fresh load; 
reopening the app keeps the previous page.

With the server running, the NAC should show **NAC tools**.

![NAC tools UI loaded on the unit](img/nac-tools.png)

In a second terminal, from this repository root:

```powershell
python scripts/nac_browser_command.py query page-context --wait 30
python scripts/nac_browser_command.py query device-info --wait 30
```

Look for `REPORT SAVED` in the server terminal. Reports are under
`analysis/browser-evidence/live-reports/` as timestamped TXT/JSON files;
`latest.txt` contains the most recent report. You can also use the NAC's
**Inspect**, **Device info**, **Send bridges**, **Export JS** and **Capabilities** buttons.

### 4. Install the persistent loader (optional)

The NAC browser exposes a `System.Settings` native JavaScript bridge that
persists key-value pairs to `/tmp/WebBrowser.ini` on the NAC (`[General]`
section). The NACL v3 loader stored in key `'L'` is a self-contained reconnect
loop: it shows an animated spinner and retries the WebSocket connection every
two seconds, so reopening the browser menu is enough to reconnect — no reboot
needed when the server starts late.

With the app still open in NAC tools, run from this repository root:

```
python examples/run-install-loader.py
```

or

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\examples\run-install-loader.ps1
```

The script writes the loader to `System.Settings['L']`, waits two seconds for
the debounced `Save()` to settle, then reads the value back to verify the
`/* NACL v3 */` marker. Expected output:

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

Once installed, you can switch **URL_PSA** to this shorter 80-byte bootstrap:

```text
data:text/html,<body onload=H='0xc0a86403/a';eval(System.Settings.Value('L'))>
```

Replace `0xc0a86403` with your PC's hex IP as before. The bootstrap sets the
global `H` to the WebSocket host and calls the stored loader directly.

## Build on it

The WebBrowser on the NAC is Safari 6-era browser platform with an ES5/CSS2. So what we can do is limited.

The runtime is just these files; keep their relative paths:

| File | Purpose |
| --- | --- |
| `analysis/browser-probe/http-sys-websocket-command-server.ps1` | Windows server: HTTP.sys backend, PowerShell 5.1 |
| `analysis/browser-probe/websocket_command_server.py` | Cross-platform server: HTTP.sys on Windows, TCP socket on Linux/macOS, Python 3.8+ |
| `analysis/browser-probe/websocket-command-app.js` | NAC UI, collectors, command polling and probe execution |
| `scripts/nac_browser_command.py` | Writes commands to a local file queue and reads their status |

Edit the app and tap **Reload app** to fetch it again. App-only edits need no
server restart or calibration change. After a server restart, reload the app
to obtain the new session token.

For a first example, [run a function on NAC and log its result on the PC](examples/README.md):

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\examples\run-add-numbers.ps1
```

The NAC adds two numbers and returns `42` with a greeting and browser platform.
The PC prints the returned object and saves it beside the timestamped report.

Probes are synchronous JavaScript function bodies with a return value, limited
to 2,048 UTF-8 bytes. Use ES5 syntax for this older browser. They can access native
bridges, so review calls before running them. More commands, limits, troubleshooting
and optional host tests are in the [reference](docs/REFERENCE.md).

## Stop or restore

Stop the PC server with **Ctrl+C**. To restore the stock startup behavior, use
diagnostics to restore your saved **URL_PSA**.

## AI notes

This setup can be used to run probes using an AI Agent. The agent can generate JavaScript code to run on the NAC, and the results can be sent back to the agent for further analysis. This allows for automated testing and exploration of the NAC's browser capabilities, vulnerabilities.