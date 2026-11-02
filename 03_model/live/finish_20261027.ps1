# 27/10/2026: người dùng bảo tắt máy khi xong việc. Task 21:00 không tự chạy bù khi máy tắt, nên script này thay nó cho phiên 27/10:
# chờ DB có giá phiên → head 1 (run_daily) → head 2 (run_h2_cron) → kiểm minipc có lời giải thích → force shutdown. Hạn 23:30.
$T = "2026-10-27"; $end = Get-Date "2026-10-27 23:30"
Set-Location $PSScriptRoot
$log = "$PSScriptRoot\finish_20261027.log"
function say($m) { "$(Get-Date -Format s) $m" | Out-File $log -Append -Encoding utf8 }
$pw = "C:\Users\NhatBang\AppData\Local\Microsoft\WindowsApps\pwsh.exe"
$P = "team_predictions\$T"
say "bắt đầu, chờ 5 phút"; Start-Sleep 300
while ((Get-Date) -lt $end) {
    if (-not (Test-Path "$P\team.json")) { & $pw -NoProfile -File run_daily.ps1 -T $T; say "head 1 exit $LASTEXITCODE, team.json: $(Test-Path "$P\team.json")" }
    if ((Test-Path "$P\team.json") -and -not (Test-Path "$P\team_with_expl.json")) { & $pw -NoProfile -File run_h2_cron.ps1; say "head 2 exit $LASTEXITCODE" }
    if (Test-Path "$P\team_with_expl.json") { break }
    Start-Sleep 900
}
while ((Get-Date) -gt (Get-Date "20:55") -and (Get-Date) -lt (Get-Date "21:15")) { Start-Sleep 60 }  # để task 21:00 (gửi team.json không lời giải thích) chạy xong trước khi kiểm
if (Test-Path "$P\team_with_expl.json") {
    $ok = ssh -n minipc "python3 -c `"import json; d = json.load(open('lb_runner/live_benchmark/predictions/$T/team.json')); print(all(p.get('explanation') for p in d['predictions']))`""
    if ($ok -ne "True") { scp -q "$P/team_with_expl.json" "minipc:lb_runner/live_benchmark/predictions/$T/team.json"; say "gửi lại team_with_expl.json (minipc thiếu lời giải thích: $ok)" }
    say "xong 27/10: $(ssh -n minipc "sha256sum lb_runner/live_benchmark/predictions/$T/team.json")"
} elseif (Test-Path "$P\team.json") { say "27/10 có head 1, chưa có head 2 trước hạn: cần chạy bù lời giải thích (seal_backfill team_h2_raw.json)" }
else { say "27/10 chưa có dữ liệu trước hạn: cần chạy bù cả phiên (seal_backfill.py)" }
say "force shutdown sau 30 giây"
shutdown.exe /s /f /t 30
