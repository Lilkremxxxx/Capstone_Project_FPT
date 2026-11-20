# Seed 2 theo người dùng 21/11 00:2x (cấu hình y như chain_v4_seeds_20261120.ps1)
Set-Location (Split-Path $PSScriptRoot)
$env:FINSTAR_PARQUET = "D:\Learning\FPT\Semester 9\AI Capstone\Training_model\FinSTAR_data_v4\data\finstar_train_table_v4.parquet"
$env:PYTHONUTF8 = 1; $env:UNSLOTH_CE_LOSS_TARGET_GB = 2
"TRAIN s2 start (user go) $(Get-Date -Format s)" | Out-File runs\t1\chain_v4_seeds_20261120.log -Append
& pwsh -NoProfile -File t1\run_overnight.ps1 -run v4_run1_s2 -trainArgs "--mu 1 --lr-lora 2e-4 --lr-head 1e-3 --bs 16 --accum 1 --epochs 1 --evals-per-epoch 8 --seed 2" -genVal 0
"TRAIN s2 done (user go) $(Get-Date -Format s)" | Out-File runs\t1\chain_v4_seeds_20261120.log -Append
