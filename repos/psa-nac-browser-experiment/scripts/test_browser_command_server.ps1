# Host-only functional tests: load function ASTs, use an in-memory WebSocket.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$source = Join-Path $root 'analysis/browser-probe/http-sys-websocket-command-server.ps1'
$tokens = $null; $parseErrors = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile($source, [ref]$tokens, [ref]$parseErrors)
if ($parseErrors.Count) { throw ($parseErrors | Out-String) }
foreach ($name in @('Get-NacCommand', 'Receive-NacReport')) {
    $function = $ast.Find({param($node) $node -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -eq $name}.GetNewClosure(), $true)
    Invoke-Expression $function.Extent.Text
}
Add-Type -TypeDefinition @'
using System;
using System.Net.WebSockets;
using System.Threading;
using System.Threading.Tasks;
public class ReportSocketMock : WebSocket {
    byte[] payload; int position;
    public ReportSocketMock(string text) { payload = System.Text.Encoding.UTF8.GetBytes(text); }
    public override WebSocketCloseStatus? CloseStatus { get { return null; } }
    public override string CloseStatusDescription { get { return null; } }
    public override string SubProtocol { get { return null; } }
    public override WebSocketState State { get { return WebSocketState.Open; } }
    public override void Abort() {} public override void Dispose() {}
    public override Task CloseAsync(WebSocketCloseStatus s, string d, CancellationToken t) { return Task.FromResult(0); }
    public override Task CloseOutputAsync(WebSocketCloseStatus s, string d, CancellationToken t) { return Task.FromResult(0); }
    public override Task SendAsync(ArraySegment<byte> b, WebSocketMessageType m, bool e, CancellationToken t) { return Task.FromResult(0); }
    public override Task<WebSocketReceiveResult> ReceiveAsync(ArraySegment<byte> b, CancellationToken t) {
        int count = Math.Min(17, Math.Min(b.Count, payload.Length-position));
        Array.Copy(payload, position, b.Array, b.Offset, count); position += count;
        return Task.FromResult(new WebSocketReceiveResult(count, WebSocketMessageType.Text, position == payload.Length));
    }
}
'@
$base = Join-Path $root ('analysis/browser-evidence/host-tests/command-test-' + [Guid]::NewGuid().ToString('N'))
$CommandDirectory = Join-Path $base 'queue'
$ReportDirectory = Join-Path $base 'reports'
[IO.Directory]::CreateDirectory($CommandDirectory) | Out-Null
$serverStarted = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() - 1000
function Queue-Test($id, $action, $ttl = 60000) {
    $now = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()
    $request = @{type='command'; id=$id; action=$action; createdAt=$now; expiresAt=$now+$ttl}
    [IO.File]::WriteAllText((Join-Path $CommandDirectory "$id.pending.json"), ($request | ConvertTo-Json))
}
function Receive-Test($report) {
    $mock = [ReportSocketMock]::new(($report | ConvertTo-Json -Depth 6 -Compress))
    return (Receive-NacReport -ReportSocket $mock -CancellationToken ([Threading.CancellationToken]::None) -Peer 'mock:0' | ConvertFrom-Json)
}
function Must-Reject($report) {
    $rejected = $false
    try { Receive-Test $report | Out-Null } catch { $rejected = $true }
    if (-not $rejected) { throw 'Expected rejection' }
}
$id = 'a' * 32
Queue-Test $id 'page-context'
$command = Get-NacCommand | ConvertFrom-Json
if ($command.id -ne $id) { throw 'Dispatch failed' }
Must-Reject @{requestId=$id; action='device-info'; kind='device-info'; text='mismatch'}
$ack = Receive-Test @{requestId=$id; action='page-context'; kind='bridge-inspection'; text='mock context'}
if (-not $ack.ok) { throw 'Save acknowledgment failed' }
$result = Get-Content -Raw (Join-Path $CommandDirectory "$id.result.json") | ConvertFrom-Json
if (-not (Test-Path -LiteralPath $result.report) -or $result.sources) { throw 'Result path mismatch' }
Must-Reject @{requestId=$id; action='page-context'; kind='bridge-inspection'; text='duplicate'}
Must-Reject @{requestId=('../bad'); action='page-context'; kind='bridge-inspection'; text='invalid id'}
$exportId = 'b' * 32
Queue-Test $exportId 'export-js'
Get-NacCommand | Out-Null
Must-Reject @{requestId=$exportId; action='export-js'; kind='javascript-files'; text='bad'; files=@(@{name='../outside'; text='x'})}
Receive-Test @{requestId=$exportId; action='export-js'; kind='javascript-files'; text='mock export'; files=@(@{name='navigation-wrappers.txt'; text='synthetic'})} | Out-Null
$result = Get-Content -Raw (Join-Path $CommandDirectory "$exportId.result.json") | ConvertFrom-Json
if (-not (Test-Path -LiteralPath (Join-Path $result.sources 'navigation-wrappers.txt'))) { throw 'Export not saved' }
Queue-Test ('c' * 32) 'device-info' -1
Queue-Test ('d' * 32) 'execute-code'
Queue-Test ('e' * 32) 'device-info' 121000
if ((Get-NacCommand | ConvertFrom-Json).type -ne 'idle') { throw 'Invalid command dispatched' }
foreach ($letter in @('c', 'd', 'e')) {
    if (-not (Test-Path -LiteralPath (Join-Path $CommandDirectory (($letter * 32) + '.rejected.json')))) { throw 'Rejected command not retained' }
}
Write-Output 'PASS: dispatch, fragmented report, correlation, durable save/export, duplicate/path/action/TTL rejection'
Write-Output "Synthetic artifacts retained: $base"
