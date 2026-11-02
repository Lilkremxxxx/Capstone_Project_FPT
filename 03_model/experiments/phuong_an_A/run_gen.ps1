# Phương án A0: sinh 200 lời giải thích val với LoRA q15b_ck800, 2 nhánh, rồi chấm. Gọi: Start-Process pwsh -ArgumentList '-NoProfile -File run_gen.ps1' -WindowStyle Hidden
$P = $PSScriptRoot
Set-Location "D:\Learning\FPT\Semester 9\AI Capstone\Training_model"
$env:PYTHONIOENCODING = "utf-8"; $env:PYTHONUTF8 = "1"; $env:UNSLOTH_CE_LOSS_TARGET_GB = "2"
$B = "D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\26_10_2026_Data_method\base"
$env:FINSTAR_PARQUET = "$B\ready_to_train_v4_4.parquet"; $env:FINSTAR_MANIFEST = "$B\ready_to_train_v4_4.manifest.json"
$PY = "C:/Users/NhatBang/.conda/envs/finstar/python.exe"
$log = "$P\run_gen.log"
"START $(Get-Date -Format s)" | Out-File $log -Encoding utf8
& $PY h2/train_h2.py --run h2/A0_base --gen-only --model Qwen/Qwen2.5-1.5B --preds "$P\preds_mhqc_live_val.parquet" --gen-n 200 *>> $log
& $PY h2/train_h2.py --run h2/A0_plus --gen-only --model Qwen/Qwen2.5-1.5B --preds "$P\preds_mhqc_live_val.parquet" --gen-n 200 --fact-extra "$P\extra_val.parquet" *>> $log
foreach ($r in "A0_base", "A0_plus") { & $PY t1/eval_head2.py --run h2/$r --emb *>> $log }
"EXIT $LASTEXITCODE $(Get-Date -Format s)" | Out-File $log -Append -Encoding utf8
