# Seed 3 (người dùng 21/11 ~02:10): chờ seed 2 xong (run_s2_20261121.ps1) rồi train ngay, cùng cấu hình.
Set-Location (Split-Path $PSScriptRoot)
$log = "runs\t1\chain_v4_seeds_20261120.log"
while (-not (Select-String -Path $log -Pattern 'TRAIN s2 done \(user go\)' -Quiet)) { Start-Sleep 60 }
if (Test-Path runs\t1\STOP) { "s3 SKIPPED (STOP) $(Get-Date -Format s)" | Out-File $log -Append; return }
$env:FINSTAR_PARQUET = "D:\Learning\FPT\Semester 9\AI Capstone\Training_model\FinSTAR_data_v4\data\finstar_train_table_v4.parquet"
$env:PYTHONUTF8 = 1; $env:UNSLOTH_CE_LOSS_TARGET_GB = 2
"TRAIN s3 start $(Get-Date -Format s)" | Out-File $log -Append
& pwsh -NoProfile -File t1\run_overnight.ps1 -run v4_run1_s3 -trainArgs "--mu 1 --lr-lora 2e-4 --lr-head 1e-3 --bs 16 --accum 1 --epochs 1 --evals-per-epoch 8 --seed 3" -genVal 0
"TRAIN s3 done $(Get-Date -Format s)" | Out-File $log -Append
