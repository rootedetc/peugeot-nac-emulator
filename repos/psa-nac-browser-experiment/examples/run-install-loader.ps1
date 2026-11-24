# Installs the NACL v3 auto-reconnect loader into System.Settings key 'L', then
# waits for the write to settle and verifies the stored value.
# Requires the PC command server and NAC tools app to be running.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$client = Join-Path $root 'scripts/nac_browser_command.py'

function Invoke-NacProbe {
    param([string]$Source)
    $output = @(& python $client query page-context --operation run-js --source $Source --wait 30)
    if ($LASTEXITCODE -ne 0) {
        throw "NAC probe failed or timed out.`n$($output -join "`n")"
    }
    $result = ($output | Select-Object -Skip 1) -join "`n" | ConvertFrom-Json
    $report = Get-Content -LiteralPath $result.request.report -Raw | ConvertFrom-Json
    return ($report.text | ConvertFrom-Json).value
}

Write-Host 'Installing NACL v3 loader into System.Settings[L]...'
$installed = Invoke-NacProbe (Join-Path $PSScriptRoot 'install-loader.js')
if ($installed.error) { throw "Install probe error: $($installed.error)" }
Write-Host "Written: $($installed.length) bytes"

# System.Settings.Save() is debounced; wait for the write to persist.
Write-Host 'Waiting for System.Settings to settle (2 s)...'
Start-Sleep -Seconds 2

Write-Host 'Verifying...'
$check = Invoke-NacProbe (Join-Path $PSScriptRoot 'verify-loader.js')
if ($check.error) { throw "Verify probe error: $($check.error)" }
Write-Host "Status : $($check.status)"
Write-Host "Version: $($check.version)"
Write-Host "Length : $($check.length)"
Write-Host "Preview: $($check.preview)"
