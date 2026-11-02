# Train MHQc_live (65 cột) cho live benchmark. Gọi: Start-Process pwsh -ArgumentList '-NoProfile -File b2\run_train_live.ps1' -WindowStyle Hidden
Set-Location "$PSScriptRoot\..\laptop_head1_xs"
$env:PYTHONIOENCODING = "utf-8"
$env:LGB_THREADS = "8"
$env:MHQC_LIVE = "1"
$env:FINSTAR_PARQUET = "D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\26_10_2026_Data_method\base\ready_to_train_v4_4.parquet"
$log = "$PSScriptRoot\train_live.log"
"START $(Get-Date -Format s)" | Out-File $log -Encoding utf8
& "C:/Users/NhatBang/.conda/envs/finstar/python.exe" train_final.py *>> $log
"EXIT $LASTEXITCODE $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
