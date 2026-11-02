# Cài pipeline tin hằng ngày trên PC1. Chạy trong PowerShell 7 tại thư mục này. Hướng dẫn: News\daily\README.md, mục "Chạy trên PC1".
#   pwsh -File cai_dat.ps1            cài môi trường riêng .venv, lấy thông tin DB, tải model, kiểm tra
#   pwsh -File cai_dat.ps1 -DatLich   đăng ký task FinSTAR_NewsDaily 20:00 T2–T6.
param([switch]$DatLich)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$env:PYTHONUTF8 = "1"; $env:PYTHONIOENCODING = "utf-8"
$BasePy = "C:/Users/NhatBang/.conda/envs/finstar/python.exe"   # chỉ dùng để tạo .venv; không cài gì vào env finstar
$Py = "$PSScriptRoot\.venv\Scripts\python.exe"

if ($DatLich) {
    $pwsh = Join-Path $PSHOME "pwsh.exe"   # đường dẫn đầy đủ: task từng lỗi 0x80070002 khi gọi `pwsh` bản Store
    $action = New-ScheduledTaskAction -Execute $pwsh -Argument "-NoProfile -File `"$PSScriptRoot\chay_news.ps1`"" -WorkingDirectory $PSScriptRoot
    $trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday -At "20:00"
    $settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -AllowStartIfOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 2)
    Register-ScheduledTask -TaskName "FinSTAR_NewsDaily" -Action $action -Trigger $trigger -Settings $settings -Force | Out-Null
    Get-ScheduledTask -TaskName "FinSTAR_NewsDaily" | Format-List TaskName, State
    exit 0
}

if (-not (Test-Path $Py)) { & $BasePy -m venv .venv }
& $Py -m pip install --upgrade pip
& $Py -m pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cu128
& $Py -m pip install -r requirements_pc1.txt

# Thông tin DB lấy trực tiếp từ minipc, không nằm trong thư mục chia sẻ. Ghi không BOM: run_daily đọc từng dòng KEY=VALUE.
$pg = ssh -o BatchMode=yes minipc "grep -E '^PG_(HOST|PORT|USER|PASSWORD|DATABASE)=' ~/FPT_Capstone/.env"
if ($LASTEXITCODE -ne 0) { throw "không ssh được minipc" }
[IO.File]::WriteAllLines("$PSScriptRoot\News\daily\state\pg.env", [string[]]$pg, (New-Object Text.UTF8Encoding($false)))

& $Py -c "from huggingface_hub import snapshot_download as d; d('BAAI/bge-m3', revision='5617a9f61b028005a4858fdac845db406aefb181'); d('cross-encoder/nli-deberta-v3-small', revision='fa2804872c3b4bd748f38c0185cc85775361e735')"

Set-Location "$PSScriptRoot\News\daily"
& $Py kiem_tra_pc1.py
exit $LASTEXITCODE
