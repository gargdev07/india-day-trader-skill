# INDIA QUANT: the scheduled tasks for an unattended paper day (the user's decision of 20 Nov 2026). Run once:
#
#     powershell -ExecutionPolicy Bypass -File scripts\install_scheduled_tasks.ps1
#
#   08:45 "INDIA QUANT session"            scripts\start_trading_day.ps1 (the supervisor stops by itself on a day NSE is
#                                          closed). With the login stored (python -m india_quant.broker.kotak
#                                          autologin-setup) nobody needs to be at the keyboard.
#   21:30 "INDIA QUANT daily forward run"  the existing qdata run, now also started when a start was missed (the PC was
#                                          asleep or off), which is what stopped qdata after 17 Nov.
#   19:30 "INDIA QUANT SPAN margins"       fix plan B15: NSE Clearing's SPAN file, and the exchange margin of the F&O
#                                          tracker's structures beside the simulator's (research/SPAN_MARGINS.md).
#   22:30 "INDIA QUANT Kotak nightly"      bounded 5-minute collection for the frozen eight-stock universe and index;
#                                          broader liquid100 history is available via a manual nightly command.
#   00:45 "INDIA QUANT qualification audit" offline frozen prospective evaluation, only when local sources are current.
# Each wakes the PC from sleep. Paper only: no task, and no code in this repository, can place a real order.
# Remove them with: Unregister-ScheduledTask -TaskName "INDIA QUANT*" -Confirm:$false

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$py = Join-Path $repo ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $py -PathType Leaf)) {
    throw "Missing project Python at $py. Existing scheduled tasks were left unchanged."
}
$qdata = Join-Path (Split-Path -Parent $repo) "qdata"
$settings = New-ScheduledTaskSettingsSet -WakeToRun -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Hours 9) -MultipleInstances IgnoreNew
$user = "$env:USERDOMAIN\$env:USERNAME"
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive

function Install($name, $at, $exe, $arguments) {
    $action = New-ScheduledTaskAction -Execute $exe -Argument $arguments -WorkingDirectory $repo
    $trigger = New-ScheduledTaskTrigger -Daily -At $at
    Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings -Principal $principal `
        -Description "INDIA QUANT (paper only). Installed by scripts\install_scheduled_tasks.ps1" -Force | Out-Null
    Write-Host ("installed: {0} at {1}" -f $name, $at)
}

Install "INDIA QUANT session" "08:45" "powershell.exe" ("-NoProfile -ExecutionPolicy Bypass -File `"{0}`"" -f (Join-Path $repo "scripts\start_trading_day.ps1"))
Install "INDIA QUANT daily forward run" "21:30" $py ("-m india_quant.live daily --root `"{0}`"" -f $qdata)
Install "INDIA QUANT SPAN margins" "19:30" $py "-m india_quant.research.span report"
Install "INDIA QUANT Kotak nightly" "22:30" $py ("-m india_quant.broker.kotak nightly --qualification-only --unattended --data-root `"{0}`"" -f $qdata)
Install "INDIA QUANT qualification audit" "00:45" $py "-m india_quant.ops qualification"
Write-Host "done. The session logs in by itself only if the login is stored: python -m india_quant.broker.kotak autologin-setup"
