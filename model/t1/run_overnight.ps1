# Train T1 -> predict (val/test head 1 + N lời giải thích val). Không tắt máy (user bỏ 19/10).
# Một run:   pwsh -File t1\run_overnight.ps1 -run run2a -trainArgs "--mu 0 --epochs 1" -genVal 0
# Nhiều run nối nhau, tách khỏi terminal:
#   Start-Process pwsh -ArgumentList '-NoProfile -File <chain.ps1>' -WindowStyle Hidden   (dùng -File: -Command làm mất ngoặc kép của -trainArgs)
# Tạm dừng chuỗi: tạo file runs\t1\STOP. Run đang chạy chạy hết; các run sau trong chuỗi bỏ qua. Xoá STOP để chạy lại.
param([string]$run = "run1", [string]$trainArgs = "--bs 8 --accum 2", [int]$genVal = 200)
$ErrorActionPreference = "Continue"
if (Test-Path (Join-Path (Split-Path $PSScriptRoot) "runs\t1\STOP")) {
    "SKIPPED (runs\t1\STOP) $(Get-Date -Format s) run=$run" | Out-File (Join-Path (Split-Path $PSScriptRoot) "runs\t1\${run}_overnight.log") -Append
    return
}
Add-Type -Namespace W -Name P -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);' -ErrorAction SilentlyContinue
[W.P]::SetThreadExecutionState(0x80000001) | Out-Null  # ES_CONTINUOUS | ES_SYSTEM_REQUIRED: không cho máy ngủ khi đang chạy
Set-Location (Split-Path $PSScriptRoot)
$env:PYTHONUTF8 = 1
$env:HF_HUB_DISABLE_SYMLINKS_WARNING = 1
$py = $env:FINSTAR_PY ?? "python"  # Python của env finstar
$log = "runs\t1\${run}_overnight.log"
New-Item -ItemType Directory -Force runs\t1 | Out-Null
"START $(Get-Date -Format s) args=$trainArgs" | Out-File $log -Append

& $py t1\train_t1.py --run $run @($trainArgs -split ' ' | Where-Object { $_ }) *>> "runs\t1\${run}_train.log"
"TRAIN exit=$LASTEXITCODE $(Get-Date -Format s)" | Out-File $log -Append

if (Test-Path "runs\t1\$run\heads.pt") {
    & $py t1\predict_t1.py --run $run --gen-val $genVal *>> "runs\t1\${run}_predict.log"
    "PREDICT exit=$LASTEXITCODE $(Get-Date -Format s)" | Out-File $log -Append
}
"DONE $(Get-Date -Format s)" | Out-File $log -Append
