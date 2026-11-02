# Chạy run_mhqc_ext.py tách nền, log ra run_live.log. Gọi: Start-Process pwsh -ArgumentList '-NoProfile -File run.ps1' -WindowStyle Hidden
Set-Location $PSScriptRoot
$env:PYTHONIOENCODING = "utf-8"
$env:LGB_THREADS = "8"
"START $(Get-Date -Format s)" | Out-File run_live.log -Encoding utf8
& "C:/Users/NhatBang/.conda/envs/finstar/python.exe" run_mhqc_ext.py *>> run_live.log
"EXIT $LASTEXITCODE $(Get-Date -Format s)" | Out-File run_live.log -Append -Encoding utf8
