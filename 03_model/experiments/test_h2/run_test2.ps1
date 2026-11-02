# T-011 lần 2 (FROZEN.md "LẦN 2"): kịch bản đúng sau khi sửa tên lớp. Val A0_fix (mốc) rồi test 1.000 mẫu, rồi phiên live 27/10 + tắt máy.
$P = $PSScriptRoot
Set-Location "D:\Learning\FPT\Semester 9\AI Capstone\Training_model"
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"; $env:UNSLOTH_CE_LOSS_TARGET_GB = "2"
$B = "D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\26_10_2026_Data_method\base"
$env:FINSTAR_PARQUET = "$B\ready_to_train_v4_4.parquet"; $env:FINSTAR_MANIFEST = "$B\ready_to_train_v4_4.manifest.json"
$env:FINSTAR_OLLAMA = "http://localhost:11435"
$PY = "C:/Users/NhatBang/.conda/envs/finstar/python.exe"
$log = "$P\run_test2.log"
"START $(Get-Date -Format s)" | Out-File $log -Encoding utf8
$A = "D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\Seperate_task\phuong_an_A\preds_mhqc_live_val.parquet"
& $PY h2/train_h2.py --run h2/A0_fix --gen-only --model Qwen/Qwen2.5-1.5B --preds $A --gen-n 200 *>> $log
& $PY t1/eval_head2.py --run h2/A0_fix --emb *>> $log
$env:FINSTAR_D3 = "1"
& $PY h2/train_h2.py --run h2/q15b_ck800 --gen-only --model Qwen/Qwen2.5-1.5B --gen-split test --gen-n 1000 --preds "$P\preds_mhqc_test.parquet" *>> $log
if ($LASTEXITCODE -eq 0) { & $PY t1/eval_head2.py --run h2/q15b_ck800 --split test --emb *>> $log }
Remove-Item Env:FINSTAR_D3
"EXIT $LASTEXITCODE $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
& "C:\Users\NhatBang\AppData\Local\Microsoft\WindowsApps\pwsh.exe" -NoProfile -File "D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\Seperate_task\b2\finish_20261027.ps1"
