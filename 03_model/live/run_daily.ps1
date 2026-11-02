# Dự báo head 1 (MHQc_live) phiên hôm nay → minipc predictions/<ngày>/team.json; seal.py 07:30 niêm phong (PROTOCOL §8, 26/10).
# Lịch: schtasks FinSTAR_TeamDaily, 21:00 T2–T6. Chạy tay: pwsh -File run_daily.ps1 [-T 2026-10-27]
param([string]$T = (Get-Date -Format "yyyy-MM-dd"))
Set-Location $PSScriptRoot
$env:PYTHONIOENCODING = "utf-8"
$log = "$PSScriptRoot\daily.log"
function say($m) { "$(Get-Date -Format s) $T $m" | Out-File $log -Append -Encoding utf8 }
$R = "~/FPT_Capstone/New_method_training/Seperate_task/b2"
$LB = "~/lb_runner/live_benchmark"
# Chạy lại sau khi head 2 xong sẽ ghi đè bản có lời giải thích trên minipc bằng bản chỉ có head 1.
if (Test-Path "team_predictions/$T/team_with_expl.json") { say "bỏ qua: phiên đã có lời giải thích"; exit 0 }
$sealed = ssh minipc "cd $LB && /home/nhatbang/miniconda3/envs/lb/bin/python -c `"import lib; print('$T' in {e['session'] for e in lib.ledger()})`""
if ($sealed -ne "False") { say "bỏ qua: phiên đã niêm phong hoặc không kiểm được ($sealed)"; exit 0 }
ssh minipc "cd $R && ~/FPT_Capstone/.venv/bin/python build_live_features.py --start $T --end $T --out daily/live_feats_$T.parquet" 2>&1 | Out-File $log -Append -Encoding utf8
if ($LASTEXITCODE -ne 0) { say "lỗi dựng đặc trưng"; exit 1 }
New-Item -ItemType Directory -Force daily | Out-Null
scp -q "minipc:FPT_Capstone/New_method_training/Seperate_task/b2/daily/live_feats_$T.parquet" "daily/"
$n = & "C:/Users/NhatBang/.conda/envs/finstar/python.exe" -c "import pandas as pd; print(len(pd.read_parquet('daily/live_feats_$T.parquet')))"
if ($n -eq "0") { say "không có phiên (nghỉ lễ / DB chưa có giá)"; exit 0 }
& "C:/Users/NhatBang/.conda/envs/finstar/python.exe" predict_live.py --feats "daily/live_feats_$T.parquet" --universe lb_universe.json --out team_predictions --sessions $T *>> $log
if ($LASTEXITCODE -ne 0) { say "lỗi dự báo"; exit 1 }
ssh minipc "mkdir -p $LB/predictions/$T"
scp -q "team_predictions/$T/team.json" "minipc:lb_runner/live_benchmark/predictions/$T/team.json"
say "xong: $(ssh minipc "sha256sum $LB/predictions/$T/team.json")"
# Head 2 chạy liền sau head 1 vì PC1 hay tắt qua đêm (T-039, PROTOCOL §8, 30/10). Lỗi thì task 06:30 chạy lại.
& "$PSScriptRoot\run_h2_cron.ps1"
exit $LASTEXITCODE
