# Chuỗi 20/11/2026 (HANDOFF_T1_TEST): predict v4_run1, train seed 1 ngay (14:5x, người dùng cho phép), seed 2 (>=22:30). Tránh lịch live 19:45-22:30 và 06:15-07:15.
$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot)
$env:FINSTAR_PARQUET = "D:\Learning\FPT\Semester 9\AI Capstone\Training_model\FinSTAR_data_v4\data\finstar_train_table_v4.parquet"
$env:PYTHONUTF8 = 1; $env:UNSLOTH_CE_LOSS_TARGET_GB = 2
$py = "C:\Users\NhatBang\.conda\envs\finstar\python.exe"
$log = "runs\t1\chain_v4_seeds_20261120.log"
function L($m) { "$m $(Get-Date -Format s)" | Out-File $log -Append }
function WaitUntil([datetime]$t) {
    while ((Get-Date) -lt $t) { Start-Sleep 60 }
}
$base = "--mu 1 --lr-lora 2e-4 --lr-head 1e-3 --bs 16 --accum 1 --epochs 1 --evals-per-epoch 8"
# predict v4_run1 đã xong 14:43 ở lần chạy đầu của chuỗi; khoảng 15:00 người dùng cho train seed 1 ngay
L "TRAIN s1 start"
& pwsh -NoProfile -File t1\run_overnight.ps1 -run v4_run1_s1 -trainArgs "$base --seed 1" -genVal 0
L "TRAIN s1 done"
WaitUntil ([datetime]'2026-11-20 22:30')
L "TRAIN s2 start"
& pwsh -NoProfile -File t1\run_overnight.ps1 -run v4_run1_s2 -trainArgs "$base --seed 2" -genVal 0
L "TRAIN s2 done"
