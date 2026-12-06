# Head 2 cho phiên T: PC1 dựng fact sheet (h2_facts/build_day.sh, khoảng 4 phút; trước 16/11 chạy trên minipc) → PC1 sinh + chấm (gen_live_h2.py, GPU)
# → <Preds>/<T>/team_with_expl.json. Không tự gửi lên minipc: chỉ dùng cho benchmark khi PROTOCOL §8 đã ghi pipeline này.
# Chạy tay: pwsh -File run_h2_day.ps1 -T 2026-10-27 [-Preds dry -Out dry_expl]
param([string]$T = (Get-Date -Format "yyyy-MM-dd"), [string]$Preds = "team_predictions", [string]$Out = "explanations")
Set-Location $PSScriptRoot
$py = $env:FINSTAR_PY ?? "python"  # Python của env finstar
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"; $env:UNSLOTH_CE_LOSS_TARGET_GB = "2"
$B = $env:FINSTAR_DATA_DIR  # thư mục chứa ready_to_train_v4_4.parquet + manifest
if (-not $B) { Write-Error "chưa đặt FINSTAR_DATA_DIR"; exit 1 }
$env:FINSTAR_PARQUET = "$B\ready_to_train_v4_4.parquet"; $env:FINSTAR_MANIFEST = "$B\ready_to_train_v4_4.manifest.json"
$log = "$PSScriptRoot\h2_day.log"
function say($m) { "$(Get-Date -Format s) $T $m" | Out-File $log -Append -Encoding utf8 }
if (-not (Test-Path "$Preds\$T\team.json")) { say "chưa có team.json (head 1) của phiên này"; exit 1 }
$D = $T -replace "-", ""
# Fact sheet dựng trên PC1 từ 16/11/2026 (minipc hết RAM 05, 09, 10/11): bản chép h2_facts ở ~/FPT_Capstone (junction →
# D:\finstar_h2home), env h2facts cùng phiên bản pandas/pyarrow với minipc (13/11 dựng lại khớp từng byte); DB đọc qua ssh minipc.
# FINSTAR_H2_FACTS: h2_facts working copy (default: the one in this repository); FINSTAR_BASH: bash for build_day.sh.
$F = $env:FINSTAR_H2_FACTS ?? (Resolve-Path "$PSScriptRoot\..\..\data_pipeline\ground_truth\h2_facts").Path
$bash = $env:FINSTAR_BASH ?? (Get-Command bash -ErrorAction SilentlyContinue).Source ?? "C:\Program Files\Git\bin\bash.exe"
if ($env:FINSTAR_PY_FACTS) { $env:PY = $env:FINSTAR_PY_FACTS }  # env h2facts; không đặt thì build_day.sh dùng ~/FPT_Capstone/.venv
& $bash -c "cd '$($F -replace '\\','/')' && ./build_day.sh $T" 2>&1 | Select-Object -Last 3 | Out-File $log -Append -Encoding utf8
if ($LASTEXITCODE -ne 0) { say "lỗi dựng fact sheet (exit $LASTEXITCODE; 2 = DB chưa đủ dữ liệu phiên)"; exit 1 }
New-Item -ItemType Directory -Force h2_facts_live | Out-Null
Copy-Item "$F\live\fact_sheets_$D.parquet" "h2_facts_live\" -Force
# Archive copy on the data server (production); FINSTAR_REMOTE_FACTS=none skips it.
$RF = $env:FINSTAR_REMOTE_FACTS ?? "FPT_Capstone/New_method_training/Seperate_task/b2/h2_facts/live"
$M = "$RF/fact_sheets_$D.parquet"
if ($RF -ne "none") { ssh -n minipc "test -e $M"; if ($LASTEXITCODE -ne 0) { scp -q "$F\live\fact_sheets_$D.parquet" "minipc:$M" } }  # bản lưu, không ghi đè
& $py "$PSScriptRoot\gen_live_h2.py" --facts "h2_facts_live/fact_sheets_$D.parquet" `
    --preds $Preds --out $Out --sessions $T *>> $log
if ($LASTEXITCODE -ne 0) { say "lỗi sinh head 2"; exit 1 }
say "xong: $Preds\$T\team_with_expl.json"
