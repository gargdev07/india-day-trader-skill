# INDIA QUANT: start every paper book for one NSE session. Run it at 08:45-08:55 IST, from any PowerShell:
#
#     powershell -ExecutionPolicy Bypass -File scripts\start_trading_day.ps1
#
# Opens three windows, each running until 15:40 IST:
#   1. news service          python -m india_quant.news run
#   2. live feed + main book  python -m india_quant.intraday live   (asks for the Kotak login in ITS OWN window, hidden
#                             prompts; nothing is stored, nothing is passed on the command line)
#   3. intraday SHADOW book  python -m india_quant.intraday shadow  (7 unapproved intraday strategies, simulated orders)
# It also starts the daily paper engine if it is not running (22 daily stock strategies in its shadow book; the
# 21:30 "INDIA QUANT daily forward run" task fetches the day's data and tracks the 18 futures/options versions).
# Paper only: no window can send an order to Kotak.

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$py = (Get-Command python).Source
$symbols = "RELIANCE,HDFCBANK,ICICIBANK,INFY,TCS,SBIN,BHARTIARTL,ITC,LT,AXISBANK"

function Open-Window($title, $command) {
    Start-Process powershell -WorkingDirectory $repo -ArgumentList @(
        "-NoExit", "-Command", "`$Host.UI.RawUI.WindowTitle = '$title'; & '$py' $command")
}

# the daily engine: start only if its status says it is not running
$status = & $py -m india_quant.engine status 2>$null | Out-String
if ($status -notmatch '"running":\s*true') {
    & $py -m india_quant.engine start --forward --data-root ..\qdata
}

Open-Window "INDIA QUANT news" "-m india_quant.news run --until 15:40"
Open-Window "INDIA QUANT live feed (log in here)" "-m india_quant.intraday live --symbols $symbols --index 'Nifty 50,Nifty Bank' --until 15:40"
Start-Sleep -Seconds 20          # let the recorder open today's journal before the shadow book follows it
Open-Window "INDIA QUANT shadow book" "-m india_quant.intraday shadow --until 15:40"

Write-Host "Started. Log in to Kotak in the 'live feed' window before 09:15 so the opening range is recorded."
Write-Host "After 15:40:  python -m india_quant.intraday session-report"
