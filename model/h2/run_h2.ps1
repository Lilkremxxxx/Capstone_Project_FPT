# Chạy một bậc head 2 qua đêm, không cho máy ngủ. Tách khỏi terminal (dùng -File, xem t1\run_overnight.ps1):
#   Start-Process pwsh -ArgumentList '-NoProfile -File h2\run_h2.ps1 -run h2/q3b -trainArgs "--model unsloth/Qwen2.5-3B --limit 30000"' -WindowStyle Hidden
param([string]$run, [string]$trainArgs)
Add-Type -Namespace W -Name P -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);' -ErrorAction SilentlyContinue
[W.P]::SetThreadExecutionState(0x80000001) | Out-Null  # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
Set-Location (Split-Path $PSScriptRoot)
$env:PYTHONUTF8 = 1
$env:HF_HUB_DISABLE_SYMLINKS_WARNING = 1
$env:UNSLOTH_CE_LOSS_TARGET_GB = 2  # q3b 22/10 chết ở bước ~640: Unsloth đo VRAM trống của cả card (cache torch giữ gần hết) ra 0 rồi tự dừng, dù mới dùng 8,6/16 GB
$py = $env:FINSTAR_PY ?? "python"  # Python của env finstar
$dir = "runs\t1\$run"
New-Item -ItemType Directory -Force $dir | Out-Null
"START $(Get-Date -Format s) args=$trainArgs" | Out-File "$dir\overnight.log" -Append
& $py h2\train_h2.py --run $run @($trainArgs -split ' ' | Where-Object { $_ }) *>> "$dir\stdout.log"
"EXIT $LASTEXITCODE $(Get-Date -Format s)" | Out-File "$dir\overnight.log" -Append
