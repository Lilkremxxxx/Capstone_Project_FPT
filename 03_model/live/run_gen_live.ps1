# Head 2 cho phiên live (gen_live_h2.py). Gọi: Start-Process pwsh -ArgumentList '-NoProfile -File run_gen_live.ps1 -S 2026-10-22,2026-10-23,2026-10-26' -WindowStyle Hidden
param([string]$S)  # -File truyền "a,b,c" thành một chuỗi
$P = $PSScriptRoot
Set-Location "D:\Learning\FPT\Semester 9\AI Capstone\Training_model"
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"; $env:UNSLOTH_CE_LOSS_TARGET_GB = "2"
$B = "D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\26_10_2026_Data_method\base"
$env:FINSTAR_PARQUET = "$B\ready_to_train_v4_4.parquet"; $env:FINSTAR_MANIFEST = "$B\ready_to_train_v4_4.manifest.json"
$log = "$P\gen_live.log"
"START $(Get-Date -Format s) $S" | Out-File $log -Append -Encoding utf8
& "C:/Users/NhatBang/.conda/envs/finstar/python.exe" "$P\gen_live_h2.py" --sessions @($S -split ",") *>> $log
"EXIT $LASTEXITCODE $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
