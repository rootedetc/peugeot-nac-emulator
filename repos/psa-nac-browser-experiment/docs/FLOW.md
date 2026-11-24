# How the setup works

## Components

The NAC initiates all WebSocket connections to the PC. The Python client talks
to the server through local files, so it does not connect directly to the NAC.

```mermaid
flowchart LR
    Diagnostic["Diagnostic tool"]

    subgraph NAC["NAC — 192.168.100.29"]
        Startup["URL_PSA startup setting<br/>100-byte data-page bootstrap"]
        Browser["Connected Apps browser<br/>websocket-command-app.js"]
        Bridges["Native JavaScript bridges<br/>Device, System, etc."]
        Startup -->|Fresh browser page| Browser
        Browser -->|Inspect or invoke reviewed methods| Bridges
    end

    subgraph PC["Windows PC — 192.168.100.3"]
        App["websocket-command-app.js<br/>App source on disk"]
        Server["PowerShell command server<br/>HTTP.sys / TCP 80"]
        CLI["nac_browser_command.py"]
        Queue["command-queue/<br/>Requests and result references"]
        Reports["live-reports/<br/>TXT, JSON and source exports"]
        App -->|Read and inject session token| Server
        CLI -->|Write request| Queue
        Queue -->|Read pending request| Server
        Server -->|Write dispatch and result state| Queue
        Queue -->|Read status and result paths| CLI
        Server -->|Save report| Reports
    end

    Diagnostic -.->|Back up, set or restore| Startup
    Browser -->|Fetch app, poll commands, upload reports| Server
    Server -->|App source, command JSON, save acknowledgment| Browser
```

The network endpoint is `ws://0xc0a86403/a` (`0xc0a86403` = `192.168.100.3`).
The server registers `http://0xc0a86403:80/a/` to accept WebSocket upgrades.

## Startup and one command

```mermaid
sequenceDiagram
    actor User as Researcher
    participant NAC as NAC browser
    participant Server as PC command server
    participant App as App source file
    participant CLI as PC Python client
    participant Queue as Local command queue
    participant Reports as Local reports

    User->>Server: Start listener
    Note over User,NAC: Diagnostics: back up URL_PSA, set bootstrap, verify readback
    User->>NAC: Start a fresh Connected Apps page
    NAC->>Server: Bootstrap opens WebSocket /a
    Server->>App: Read current JavaScript
    App-->>Server: App source
    Server-->>NAC: App source with current session token
    NAC->>NAC: Evaluate app and show NAC tools

    User->>CLI: Query page-context --wait 30
    CLI->>Queue: Write ID.pending.json
    Note over NAC,Server: App polls about every two seconds when available
    NAC->>Server: Open /a?command=1 with token
    Server->>Queue: Validate pending command and mark dispatched
    Server-->>NAC: Command JSON with request ID
    NAC->>NAC: Close poll connection and collect result
    NAC->>Server: Open /a?report=1 with token and send report JSON
    Server->>Reports: Save timestamped TXT/JSON and latest.txt
    Server->>Queue: Write ID.result.json with report paths
    Server-->>NAC: Save acknowledgment
    CLI->>Queue: Read result state
    Queue-->>CLI: Report paths
    CLI-->>User: Print result
```

With no valid queued command, the server replies `idle` and the app polls again.
Manual NAC buttons collect and upload reports without a queued PC command.

Edit the app file and tap **Reload app** to repeat the app-fetch step. Restarting
the server changes its session token, so reload the app afterward. A saved report
confirms delivery; inspect its contents to determine whether the operation succeeded.