# Dự báo head 1 (MHQc_live) phiên hôm nay → minipc predictions/<ngày>/team.json; seal.py 07:30 niêm phong (PROTOCOL §8, 26/10).
# Lịch: schtasks FinSTAR_TeamDaily, 21:00 T2–T6. Chạy tay: pwsh -File run_daily.ps1 [-T 2026-10-27]
param([string]$T = "")
if (-not $T) {
    # Task 21:00 chạy bù sau 0 giờ (StartWhenAvailable) vẫn là phiên hôm trước, còn kịp trước giờ niêm phong 07:30 (08/11).
    $d = Get-Date
    if ($d.Hour -lt 7) { $d = $d.AddDays(-1) }
    # Bật máy cuối tuần thì chạy bù phiên thứ Sáu (21/11 bỏ lỡ 20/11 vì lấy nhầm ngày thứ Bảy).
    while ($d.DayOfWeek -in 'Saturday', 'Sunday') { $d = $d.AddDays(-1) }
    $T = $d.ToString("yyyy-MM-dd")
}
Set-Location $PSScriptRoot
$py = $env:FINSTAR_PY ?? "python"  # Python của env finstar
$env:PYTHONIOENCODING = "utf-8"
$log = "$PSScriptRoot\daily.log"
function say($m) { "$(Get-Date -Format s) $T $m" | Out-File $log -Append -Encoding utf8 }
# Chạy lần lượt (16/11): bật máy muộn thì 3 task cùng chạy; tin tức (đẩy DB cho fact sheet) phải xong trước. Chờ tối đa 60 phút.
$t0 = Get-Date
while ((Get-ScheduledTask -TaskName FinSTAR_NewsDaily -ErrorAction SilentlyContinue).State -eq "Running" -and ((Get-Date) - $t0).TotalMinutes -lt 60) { Start-Sleep 20 }
# Production paths on the data server (ssh alias minipc); override for another deployment.
$R = $env:FINSTAR_REMOTE_B2 ?? "~/FPT_Capstone/New_method_training/Seperate_task/b2"
$LB = $env:LB_REMOTE_RUNNER ?? "~/lb_runner/live_benchmark"
# Chạy lại sau khi head 2 xong sẽ ghi đè bản có lời giải thích trên minipc bằng bản chỉ có head 1.
if (Test-Path "team_predictions/$T/team_with_expl.json") { say "bỏ qua: phiên đã có lời giải thích"; exit 0 }
$sealed = ssh minipc "cd $LB && ~/miniconda3/envs/lb/bin/python -c `"import lib; print('$T' in {e['session'] for e in lib.ledger()})`""
if ($sealed -ne "False") { say "bỏ qua: phiên đã niêm phong hoặc không kiểm được ($sealed)"; exit 0 }
# Chờ minipc hết bài `llm_done` (task tin 20:00 đẩy DB xong) rồi mới dựng đặc trưng: 11/11 và 13/11 head 1 chạy trước tin
# (GUI_PC1_cho_tin_truoc_khi_du_bao.md, 16/11). Tối đa 2 giờ; không đọc được minipc thì chạy tiếp.
$N = $env:FINSTAR_REMOTE_NEWS_DAILY ?? "~/FPT_Capstone/news_daily_pc1/News/daily"
# Chỉ đếm bài bước B sẽ đẩy tối nay; bài chờ Gemini kiểm số liệu (adj_status pending/failed < 3 lần) để lượt 19:00 sau (19/11).
$chk = "import pandas as pd, stage_a; d = pd.read_parquet('state/stage.parquet'); print(len(stage_a.ready_for_stage_b(d)))"
$deadline = (Get-Date).AddHours(2)
$prev = $null
while ($true) {
    $pending = ssh -n minipc "cd $N && ~/FPT_Capstone/.venv/bin/python -c `"$chk`""
    if ($pending -eq "0") { break }
    # 19/11: bài gắn nhiều mã bị bước B bỏ qua nên kẹt `llm_done` mãi; 5 phút không giảm thì coi là kẹt, chạy tiếp.
    if ($pending -eq $prev) { say "CẢNH BÁO: $pending bài kẹt llm_done không giảm sau 5 phút, dự báo với tin đang có"; break }
    $prev = $pending
    if ($pending -notmatch '^\d+$') { say "CẢNH BÁO: không kiểm được tin chờ đẩy DB ($pending), dự báo với tin đang có"; break }
    if ((Get-Date) -ge $deadline) { say "CẢNH BÁO: chờ 2 giờ vẫn còn $pending bài chưa đẩy DB, dự báo với tin đang có"; break }
    say "còn $pending bài tin chưa đẩy DB, chờ 5 phút"; Start-Sleep -Seconds 300
}
ssh minipc "cd $R && ~/FPT_Capstone/.venv/bin/python build_live_features.py --start $T --end $T --out daily/live_feats_$T.parquet" 2>&1 | Out-File $log -Append -Encoding utf8
if ($LASTEXITCODE -ne 0) { say "lỗi dựng đặc trưng"; exit 1 }
New-Item -ItemType Directory -Force daily | Out-Null
scp -q "minipc:$($R -replace '^~/','')/daily/live_feats_$T.parquet" "daily/"
$n = & $py -c "import pandas as pd; print(len(pd.read_parquet('daily/live_feats_$T.parquet')))"
if ($n -eq "0") { say "không có phiên (nghỉ lễ / DB chưa có giá)"; exit 0 }
& $py predict_live.py --feats "daily/live_feats_$T.parquet" --universe lb_universe.json --out team_predictions --sessions $T *>> $log
if ($LASTEXITCODE -ne 0) { say "lỗi dự báo"; exit 1 }
ssh minipc "mkdir -p $LB/predictions/$T"
scp -q "team_predictions/$T/team.json" "minipc:$($LB -replace '^~/','')/predictions/$T/team.json"
say "xong: $(ssh minipc "sha256sum $LB/predictions/$T/team.json")"
# Head 2 chạy liền sau head 1 vì PC1 hay tắt qua đêm (T-039, PROTOCOL §8, 30/10). Lỗi thì task 06:30 chạy lại.
$env:FINSTAR_CHAIN = "1"  # run_h2_cron không chờ TeamDaily (chính task này)
& "$PSScriptRoot\run_h2_cron.ps1"
exit $LASTEXITCODE
