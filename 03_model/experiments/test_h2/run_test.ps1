# T-011 / D3: chấm test MỘT LẦN cho head 2 (luật: Training_model/runs/FROZEN.md). Chỉ chạy một lần. Gọi:
# Start-Process pwsh -ArgumentList '-NoProfile -File run_test.ps1' -WindowStyle Hidden
$P = $PSScriptRoot
Set-Location "D:\Learning\FPT\Semester 9\AI Capstone\Training_model"
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"; $env:UNSLOTH_CE_LOSS_TARGET_GB = "2"
$B = "D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\26_10_2026_Data_method\base"
$env:FINSTAR_PARQUET = "$B\ready_to_train_v4_4.parquet"; $env:FINSTAR_MANIFEST = "$B\ready_to_train_v4_4.manifest.json"
$env:FINSTAR_D3 = "1"; $env:FINSTAR_OLLAMA = "http://localhost:11435"
$PY = "C:/Users/NhatBang/.conda/envs/finstar/python.exe"
$log = "$P\run_test.log"
"START $(Get-Date -Format s)" | Out-File $log -Encoding utf8
& $PY h2/train_h2.py --run h2/q15b_ck800 --gen-only --model Qwen/Qwen2.5-1.5B --gen-split test --gen-n 1000 --preds "$P\preds_mhqc_test.parquet" *>> $log
if ($LASTEXITCODE -eq 0) { & $PY t1/eval_head2.py --run h2/q15b_ck800 --split test --emb *>> $log }
"EXIT $LASTEXITCODE $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
