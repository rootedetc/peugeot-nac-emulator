# Requires the PC command server and NAC tools app to be running.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$client = Join-Path $root 'scripts/nac_browser_command.py'
$source = Join-Path $PSScriptRoot 'add-numbers.js'

# The CLI prints a request ID on its first line, then the result JSON.
$output = @(& python $client query page-context --operation run-js --source $source --wait 30)
if ($LASTEXITCODE -ne 0) {
    throw "NAC command failed or timed out. Check its status before retrying.`n$($output -join "`n")"
}
$result = ($output | Select-Object -Skip 1) -join "`n" | ConvertFrom-Json

# Read this request's report, rather than latest.txt (which another report may replace).
$report = Get-Content -LiteralPath $result.request.report -Raw | ConvertFrom-Json
$reply = $report.text | ConvertFrom-Json
$json = $reply.value | ConvertTo-Json -Depth 10
$logPath = [IO.Path]::ChangeExtension($result.request.report, 'value.json')
Set-Content -LiteralPath $logPath -Value $json -Encoding UTF8

Write-Output 'Result returned by NAC:'
Write-Output $json
Write-Output "Logged on PC: $logPath"
