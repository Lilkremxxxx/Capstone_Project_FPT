# Task PC1 FinSTAR_TeamH2 06:30 T2–T6 (PROTOCOL §8, 27/10): head 2 cho phiên mới nhất có team.json (head 1, 21:00) mà chưa
# có lời giải thích → minipc predictions/<t>/team.json, trước seal.py 07:30. -Dry: chỉ chạy thử 26/10 vào dry_ssh/, không gửi gì.
# (27/10 thử cho minipc ssh sang gọi file này: ssh.exe lồng trong phiên sshd của Windows treo không thoát, nên dùng task PC1.)
param([switch]$Dry)
Set-Location $PSScriptRoot
$log = "$PSScriptRoot\h2_day.log"
function say($m) { "$(Get-Date -Format s) cron $m" | Out-File $log -Append -Encoding utf8 }
if ($Dry) {
    New-Item -ItemType Directory -Force dry_ssh\2026-10-26 | Out-Null
    Copy-Item team_predictions\2026-10-26\team.json dry_ssh\2026-10-26\ -Force
    & pwsh -NoProfile -File "$PSScriptRoot\run_h2_day.ps1" -T 2026-10-26 -Preds dry_ssh -Out dry_ssh_expl
    say "dry exit $LASTEXITCODE"; exit $LASTEXITCODE
}
# Chạy lần lượt (16/11): task TeamH2 tự chạy thì chờ tin tức và head 1 (TeamDaily, nó tự gọi head 2) xong trước, tối đa 120 phút.
if (-not $env:FINSTAR_CHAIN) {
    $t0 = Get-Date
    while ((Get-ScheduledTask -TaskName FinSTAR_NewsDaily, FinSTAR_TeamDaily -ErrorAction SilentlyContinue | Where-Object State -eq "Running") -and ((Get-Date) - $t0).TotalMinutes -lt 120) { Start-Sleep 30 }
}
$T = Get-ChildItem team_predictions -Directory | Where-Object { (Test-Path "$($_.FullName)\team.json") -and -not (Test-Path "$($_.FullName)\team_with_expl.json") } |
    Sort-Object Name | Select-Object -Last 1 -ExpandProperty Name
if (-not $T) { say "không có phiên chờ head 2"; exit 0 }
$LB = $env:LB_REMOTE_RUNNER ?? "~/lb_runner/live_benchmark"  # production path on the data server
$sealed = ssh -n minipc "cd $LB && ~/miniconda3/envs/lb/bin/python -c `"import lib; print('$T' in {e['session'] for e in lib.ledger()})`""
if ($sealed -ne "False") { say "$T bỏ qua: đã niêm phong hoặc không kiểm được ($sealed)"; exit 0 }
& pwsh -NoProfile -File "$PSScriptRoot\run_h2_day.ps1" -T $T
if ($LASTEXITCODE -ne 0) { say "$T lỗi head 2: team.json trên minipc giữ explanation = null"; exit 1 }
scp -q "team_predictions/$T/team_with_expl.json" "minipc:$($LB -replace '^~/','')/predictions/$T/team.json"
say "$T xong: $(ssh -n minipc "sha256sum $LB/predictions/$T/team.json")"
