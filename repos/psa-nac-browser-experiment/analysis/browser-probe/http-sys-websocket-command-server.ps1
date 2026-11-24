param(
    [ValidateSet('Serve', 'Reserve', 'RemoveReservation')]
    [string]$Action = 'Serve',
    [string]$Prefix = 'http://+:80/a/',
    [string]$AppScript = (Join-Path $PSScriptRoot 'websocket-command-app.js'),
    [string]$CommandDirectory = (Join-Path $PSScriptRoot '..\browser-evidence\command-queue'),
    [string]$LockDirectory = (Join-Path ([IO.Path]::GetTempPath()) 'NacBrowserCommandLocks'),
    [string]$ReportDirectory = (Join-Path $PSScriptRoot '..\browser-evidence\live-reports')
)

$ErrorActionPreference = 'Stop'
if (-not $Prefix.StartsWith('http://') -or -not $Prefix.EndsWith('/')) {
    throw 'Prefix must be an HTTP URL ending in a slash.'
}

$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = [Security.Principal.WindowsPrincipal]::new($identity)
$sid = $identity.User.Value

if ($Action -ne 'Serve') {
    if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'URL reservation changes require an elevated PowerShell window.'
    }
    $reservation = & netsh.exe http show urlacl "url=$Prefix" 2>&1
    $reservationExists = $LASTEXITCODE -eq 0
    if ($Action -eq 'Reserve') {
        if ($reservationExists) {
            if (($reservation -join "`n") -notlike "*$sid*") {
                throw "An existing reservation belongs to another identity: $Prefix"
            }
            Write-Host "Reservation already exists for this user: $Prefix"
            return
        }
        & netsh.exe http add urlacl "url=$Prefix" "sddl=D:(A;;GX;;;$sid)"
    } else {
        if (-not $reservationExists) {
            Write-Host "No reservation to remove: $Prefix"
            return
        }
        if (($reservation -join "`n") -notlike "*$sid*") {
            throw 'Refusing to remove a reservation belonging to another identity.'
        }
        & netsh.exe http delete urlacl "url=$Prefix"
    }
    if ($LASTEXITCODE -ne 0) {
        throw "netsh failed with exit code $LASTEXITCODE."
    }
    return
}

if (-not (Test-Path -LiteralPath $AppScript -PathType Leaf)) {
    throw "Application script does not exist: $AppScript"
}

$CommandDirectory = [IO.Path]::GetFullPath($CommandDirectory)
[IO.Directory]::CreateDirectory($CommandDirectory) | Out-Null
$commandToken = [Guid]::NewGuid().ToString('N') + [Guid]::NewGuid().ToString('N')
$serverStarted = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()

function Get-NacCommand {
    foreach ($item in (Get-ChildItem -LiteralPath $CommandDirectory -Filter '*.pending.json' | Sort-Object LastWriteTimeUtc, Name)) {
        try {
            if ($item.Length -gt 4096) { throw 'Command exceeds 4096 bytes.' }
            $request = [IO.File]::ReadAllText($item.FullName) | ConvertFrom-Json
            $id = $item.Name.Replace('.pending.json', '')
            if ($id -cnotmatch '^[a-f0-9]{32}$' -or $request.id -cne $id -or
                $request.type -cne 'command' -or $request.action -cnotin @(
                    'capabilities', 'bridges', 'device-info', 'export-js', 'inspect-bridge', 'page-context')) {
                throw 'Invalid command identity or action.'
            }
            if ($request.action -ceq 'inspect-bridge' -and $request.bridge -cnotin @(
                    'Device', 'System', 'HMI', 'Car', 'AIRQ', 'Navi', 'Navigation', 'Connectivity',
                    'Radio', 'Media', 'MediaAudio', 'Phone', 'Privacy', 'Testing')) {
                throw 'Invalid bridge.'
            }
            $nowMs = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
            if ($request.createdAt -lt $serverStarted -or $request.createdAt -gt ($nowMs + 5000) -or
                $request.expiresAt -le $nowMs -or ($request.expiresAt - $request.createdAt) -gt 120000) {
                throw 'Expired command or command from a previous server session.'
            }
            [IO.File]::Move($item.FullName, (Join-Path $CommandDirectory "$id.dispatched.json"))
            Write-Host "COMMAND DISPATCH id=$id action=$($request.action)"
            return ($request | ConvertTo-Json -Compress)
        } catch {
            if (Test-Path -LiteralPath $item.FullName) {
                [IO.File]::Move($item.FullName, ($item.FullName.Replace('.pending.json', '.rejected.json')))
            }
            Write-Warning "Command rejected: $($_.Exception.Message)"
        }
    }
    return '{"type":"idle"}'
}

function Get-NacQueueLockPath {
    param([string]$QueueDirectory, [string]$Directory)
    $canonical = [IO.Path]::GetFullPath($QueueDirectory).TrimEnd('\', '/').ToUpperInvariant()
    $hasher = [Security.Cryptography.SHA256]::Create()
    try {
        $hash = [BitConverter]::ToString($hasher.ComputeHash([Text.Encoding]::UTF8.GetBytes($canonical))).Replace('-', '').ToLowerInvariant()
    } finally { $hasher.Dispose() }
    return (Join-Path ([IO.Path]::GetFullPath($Directory)) "queue-$hash.lock")
}

function Open-NacQueueLock {
    param([string]$QueueDirectory, [string]$Directory)
    $path = Get-NacQueueLockPath $QueueDirectory $Directory
    [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($path)) | Out-Null
    return [IO.File]::Open($path, [IO.FileMode]::OpenOrCreate, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
}

function Receive-NacReport {
    param(
        [Net.WebSockets.WebSocket]$ReportSocket,
        [Threading.CancellationToken]$CancellationToken,
        [string]$Peer
    )

    $stream = [IO.MemoryStream]::new()
    try {
        $buffer = [byte[]]::new(4096)
        do {
            $result = $ReportSocket.ReceiveAsync([ArraySegment[byte]]::new($buffer),
                $CancellationToken).GetAwaiter().GetResult()
            if ($result.MessageType -ne [Net.WebSockets.WebSocketMessageType]::Text) {
                throw 'Expected a text report.'
            }
            if ($stream.Length + $result.Count -gt 4194304) {
                throw 'Transfer exceeds the 4 MiB limit.'
            }
            $stream.Write($buffer, 0, $result.Count)
        } while (-not $result.EndOfMessage)
        $utf8 = [Text.UTF8Encoding]::new($false, $true)
        $report = $utf8.GetString($stream.ToArray()) | ConvertFrom-Json
        if ($report.kind -notin @('bridge-inspection', 'device-info', 'bridge-snapshot', 'javascript-files') -or
            $report.text -isnot [string]) {
            throw 'Invalid report kind or text.'
        }
        $exportDirectory = $null
        $requestId = $report.requestId
        if ($null -ne $requestId) {
            if ($requestId -isnot [string] -or $requestId -cnotmatch '^[a-f0-9]{32}$') {
                throw 'Invalid request ID.'
            }
            $dispatchPath = Join-Path $CommandDirectory "$requestId.dispatched.json"
            $resultPath = Join-Path $CommandDirectory "$requestId.result.json"
            if (-not (Test-Path -LiteralPath $dispatchPath) -or (Test-Path -LiteralPath $resultPath)) {
                throw 'Unknown or already completed request.'
            }
            $dispatch = [IO.File]::ReadAllText($dispatchPath) | ConvertFrom-Json
            $expectedKind = switch ($dispatch.action) {
                'bridges' { 'bridge-snapshot' }
                'device-info' { 'device-info' }
                'export-js' { 'javascript-files' }
                default { 'bridge-inspection' }
            }
            if ($report.action -cne $dispatch.action -or $report.kind -cne $expectedKind) {
                throw 'Response does not match dispatched action.'
            }
        }
        $directory = [IO.Path]::GetFullPath($ReportDirectory)
        [IO.Directory]::CreateDirectory($directory) | Out-Null
        $now = [DateTime]::UtcNow
        $name = $now.ToString('yyyyMMddTHHmmssfff') + '-' +
            [Guid]::NewGuid().ToString('N').Substring(0, 8)
        $exportNames = @('factory-index.html', 'factory-scripts.min.js', 'navigation-wrappers.txt')
        if ($report.kind -eq 'javascript-files') {
            $seen = @{}
            foreach ($file in $report.files) {
                if ($file.name -notin $exportNames -or $file.text -isnot [string] -or
                    $seen.ContainsKey($file.name)) {
                    throw 'Invalid or duplicate JavaScript export filename.'
                }
                $seen[$file.name] = $true
            }
            $exportDirectory = Join-Path $directory "$name-sources"
            [IO.Directory]::CreateDirectory($exportDirectory) | Out-Null
            foreach ($file in $report.files) {
                [IO.File]::WriteAllText((Join-Path $exportDirectory $file.name), $file.text, $utf8)
            }
            Write-Host "SOURCES SAVED directory=$exportDirectory"
        } elseif ($stream.Length -gt 131072) {
            throw 'Report exceeds the 128 KiB limit.'
        }
        $saved = [ordered]@{
            requestId = $requestId
            action = $report.action
            receivedAt = $now.ToString('o')
            peer = $Peer
            kind = $report.kind
            text = $report.text
        }
        $json = $saved | ConvertTo-Json -Depth 4
        $readable = "Received: $($saved.receivedAt)`r`nPeer: $Peer`r`nKind: $($report.kind)`r`n`r`n$($report.text)"
        [IO.File]::WriteAllText((Join-Path $directory "$name.json"), $json, $utf8)
        [IO.File]::WriteAllText((Join-Path $directory "$name.txt"), $readable, $utf8)
        [IO.File]::WriteAllText((Join-Path $directory 'latest.txt'), $readable, $utf8)
        Write-Host "REPORT SAVED kind=$($report.kind) file=$(Join-Path $directory "$name.txt")"
        if ($null -ne $requestId) {
            $result = @{requestId=$requestId; action=$report.action; status='saved';
                report=(Join-Path $directory "$name.json"); text=(Join-Path $directory "$name.txt");
                receivedAt=$now.ToString('o'); sources=$exportDirectory}
            $temporaryResult = Join-Path $CommandDirectory "$requestId.result.tmp"
            [IO.File]::WriteAllText($temporaryResult, ($result | ConvertTo-Json), $utf8)
            [IO.File]::Move($temporaryResult, $resultPath)
        }
        return (@{ok = $true; file = "$name.txt"} | ConvertTo-Json -Compress)
    } finally {
        $stream.Dispose()
    }
}

# Exclusive queue lock: prevents two server processes consuming the same queue.
$queueLock = Open-NacQueueLock $CommandDirectory $LockDirectory
$listener = $null
try {
    Write-Host "QUEUE LOCK $(Get-NacQueueLockPath $CommandDirectory $LockDirectory)"
    $listener = [System.Net.HttpListener]::new()
    $listener.Prefixes.Add($Prefix)
    $listener.Start()
    Write-Host "LISTENING $Prefix (WebSocket application; Ctrl+C to stop)"
    while ($listener.IsListening) {
        $pending = $listener.GetContextAsync()
        while (-not $pending.IsCompleted) {
            Start-Sleep -Milliseconds 100
        }
        $context = $pending.GetAwaiter().GetResult()
        if (($context.Request.QueryString['command'] -eq '1' -or
             $context.Request.QueryString['report'] -eq '1') -and
            $context.Request.QueryString['token'] -cne $commandToken) {
            $context.Response.StatusCode = 403
            $context.Response.Close()
            continue
        }
        Write-Host "REQUEST peer=$($context.Request.RemoteEndPoint) websocket=$($context.Request.IsWebSocketRequest)"
        if (-not $context.Request.IsWebSocketRequest) {
            $page = @'
<!doctype html><meta charset="utf-8"><title>NAC application test</title>
<p>Connecting to the application...</p><script>
var socket = new WebSocket('ws://' + location.host + location.pathname);
socket.onmessage = function (e) { eval(e.data); };
socket.onerror = function () { document.body.textContent = 'WebSocket failed'; };
</script>
'@
            $bytes = [Text.Encoding]::UTF8.GetBytes($page)
            try {
                $context.Response.ContentType = 'text/html; charset=utf-8'
                $context.Response.ContentLength64 = $bytes.Length
                $context.Response.OutputStream.Write($bytes, 0, $bytes.Length)
            } finally {
                $context.Response.Close()
            }
            continue
        }
        $socket = $null
        $timeout = [Threading.CancellationTokenSource]::new(5000)
        try {
            $accepted = $context.AcceptWebSocketAsync(
                [System.Management.Automation.Language.NullString]::Value).GetAwaiter().GetResult()
            $socket = $accepted.WebSocket
            $isReport = $context.Request.QueryString['report'] -eq '1'
            if ($context.Request.QueryString['command'] -eq '1') {
                $source = Get-NacCommand
            } elseif ($isReport) {
                $source = Receive-NacReport -ReportSocket $socket -CancellationToken $timeout.Token `
                    -Peer $context.Request.RemoteEndPoint.ToString()
            } else {
                $source = [IO.File]::ReadAllText((Resolve-Path -LiteralPath $AppScript).Path)
                if (-not $source.Contains('__NAC_COMMAND_TOKEN__')) { throw 'App token marker missing.' }
                $source = $source.Replace('__NAC_COMMAND_TOKEN__', $commandToken)
            }
            $bytes = [Text.Encoding]::UTF8.GetBytes($source)
            if ($bytes.Length -gt 65536) {
                throw 'Application exceeds the 64 KiB test payload limit.'
            }
            $segment = [ArraySegment[byte]]::new($bytes)
            $socket.SendAsync($segment, [Net.WebSockets.WebSocketMessageType]::Text,
                $true, $timeout.Token).GetAwaiter().GetResult() | Out-Null
            if (-not $isReport -and $context.Request.QueryString['command'] -ne '1') {
                Write-Host "APPLICATION SENT bytes=$($bytes.Length)"
            }
            $socket.CloseAsync([Net.WebSockets.WebSocketCloseStatus]::NormalClosure,
                'Transfer complete', $timeout.Token).GetAwaiter().GetResult() | Out-Null
        } catch {
            Write-Warning "Application transfer failed: $($_.Exception.Message)"
        } finally {
            if ($null -ne $socket) {
                $socket.Dispose()
            } else {
                $context.Response.Abort()
            }
            $timeout.Dispose()
        }
    }
} finally {
    if ($null -ne $listener) { $listener.Close() }
    $queueLock.Dispose()
}
