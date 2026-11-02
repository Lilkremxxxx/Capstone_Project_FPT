# Head 2 cho phiên T: minipc dựng fact sheet (h2_facts/build_day.sh, khoảng 7 phút) → PC1 sinh + chấm (gen_live_h2.py, GPU)
# → <Preds>/<T>/team_with_expl.json. Không tự gửi lên minipc: chỉ dùng cho benchmark khi PROTOCOL §8 đã ghi pipeline này.
# Chạy tay: pwsh -File run_h2_day.ps1 -T 2026-10-27 [-Preds dry -Out dry_expl]
param([string]$T = (Get-Date -Format "yyyy-MM-dd"), [string]$Preds = "team_predictions", [string]$Out = "explanations")
Set-Location $PSScriptRoot
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"; $env:UNSLOTH_CE_LOSS_TARGET_GB = "2"
$B = "D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\26_10_2026_Data_method\base"
$env:FINSTAR_PARQUET = "$B\ready_to_train_v4_4.parquet"; $env:FINSTAR_MANIFEST = "$B\ready_to_train_v4_4.manifest.json"
$log = "$PSScriptRoot\h2_day.log"
function say($m) { "$(Get-Date -Format s) $T $m" | Out-File $log -Append -Encoding utf8 }
if (-not (Test-Path "$Preds\$T\team.json")) { say "chưa có team.json (head 1) của phiên này"; exit 1 }
$D = $T -replace "-", ""
$F = "~/FPT_Capstone/New_method_training/Seperate_task/b2/h2_facts"
ssh -n minipc "cd $F && ./build_day.sh $T" 2>&1 | Select-Object -Last 3 | Out-File $log -Append -Encoding utf8
if ($LASTEXITCODE -ne 0) { say "lỗi dựng fact sheet (exit $LASTEXITCODE; 2 = DB chưa đủ dữ liệu phiên)"; exit 1 }
New-Item -ItemType Directory -Force h2_facts_live | Out-Null
scp -q "minipc:FPT_Capstone/New_method_training/Seperate_task/b2/h2_facts/live/fact_sheets_$D.parquet" "h2_facts_live/"
& "C:/Users/NhatBang/.conda/envs/finstar/python.exe" "$PSScriptRoot\gen_live_h2.py" --facts "h2_facts_live/fact_sheets_$D.parquet" `
    --preds $Preds --out $Out --sessions $T *>> $log
if ($LASTEXITCODE -ne 0) { say "lỗi sinh head 2"; exit 1 }
say "xong: $Preds\$T\team_with_expl.json"
