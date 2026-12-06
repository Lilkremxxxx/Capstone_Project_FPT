# T-029: leak rồi logo, tách nền. Gọi: Start-Process pwsh -ArgumentList '-NoProfile -File run.ps1' -WindowStyle Hidden
Set-Location $PSScriptRoot
$py = $env:FINSTAR_PY ?? "python"  # Python của env finstar
$env:PYTHONIOENCODING = "utf-8"
$env:LGB_THREADS = "8"
"START $(Get-Date -Format s)" | Out-File run.log -Encoding utf8
foreach ($p in "leak", "logo") {
  & $py run_ablation.py $p *>> run.log
  "EXIT $p $LASTEXITCODE $(Get-Date -Format s)" | Out-File run.log -Append -Encoding utf8
}
