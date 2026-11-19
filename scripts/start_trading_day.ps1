# INDIA QUANT: start one NSE paper session. Run it at 08:45-08:55 IST, from any PowerShell:
#
#     powershell -ExecutionPolicy Bypass -File scripts\start_trading_day.ps1
#
# It opens:
#   1. the dashboard          http://127.0.0.1:8765   (python -m india_quant.ops dashboard)
#   2. the session supervisor python -m india_quant.ops session
#      The supervisor starts and watches every service: the news service, the live Kotak feed (it only records, fix plan
#      B17), the main paper book and the intraday shadow book (gap_and_go and the intraday_orb probe, fix plan B12) as
#      journal followers, restarted if they stop, and, only if it is not running, the daily engine.
#      It opens ONE more window that asks for the Kotak login (hidden prompts). Type the credentials THERE before 09:15.
# The same can be done from the dashboard's START SESSION button. Paper only: nothing can send an order to Kotak.

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$py = (Get-Command python).Source

function Open-Window($title, $command) {
    Start-Process powershell -WorkingDirectory $repo -ArgumentList @(
        "-NoExit", "-Command", "`$Host.UI.RawUI.WindowTitle = '$title'; & '$py' $command")
}

$listening = Get-NetTCPConnection -LocalPort 8765 -State Listen -ErrorAction SilentlyContinue
if (-not $listening) { Open-Window "INDIA QUANT dashboard" "-m india_quant.ops dashboard" }
Open-Window "INDIA QUANT supervisor" "-m india_quant.ops session"
Start-Sleep -Seconds 3
Start-Process "http://127.0.0.1:8765"

Write-Host "Started. Log in to Kotak in the window that asks for it, before 09:15."
Write-Host "The dashboard says READY only when the feed, both books and the news service are measured healthy."
