# Chạy tiếp q15b của laptop (bước 800 -> 1.875) bằng train_h2_resume.py, tham số y như runs/t1/h2/q15b/config.json, rồi chấm val 200.
# Kịch bản val = preds_mhqc_live_val (tên lớp đã sửa, T-032) nên so thẳng được với A0_fix (ck800, 97,5%). Chỉ val, không test.
#   Start-Process pwsh -ArgumentList '-NoProfile -File h2\run_resume.ps1' -WindowStyle Hidden
Add-Type -Namespace W -Name P -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);' -ErrorAction SilentlyContinue
[W.P]::SetThreadExecutionState(0x80000001) | Out-Null  # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
Set-Location (Split-Path $PSScriptRoot)
$env:PYTHONUTF8 = 1; $env:PYTHONIOENCODING = "utf-8"; $env:UNSLOTH_CE_LOSS_TARGET_GB = 2
$B = "D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\26_10_2026_Data_method\base"
$env:FINSTAR_PARQUET = "$B\ready_to_train_v4_4.parquet"; $env:FINSTAR_MANIFEST = "$B\ready_to_train_v4_4.manifest.json"  # data.py mặc định là v4_1
$env:FINSTAR_OLLAMA = "http://localhost:11435"
$A = "D:\Learning\FPT\Semester 9\AI Capstone\New_method_training\Seperate_task\phuong_an_A\preds_mhqc_live_val.parquet"
$PY = "C:\Users\NhatBang\.conda\envs\finstar\python.exe"
$dir = "runs\t1\h2\q15b"
"START $(Get-Date -Format s)" | Out-File "$dir\overnight.log" -Append
& $PY h2\train_h2_resume.py --run h2/q15b --model Qwen/Qwen2.5-1.5B --limit 30000 --bs 4 --accum 4 --lr 2e-4 --r 16 --max-len 1100 `
    --evals 8 --seed 0 --ckpt-every 200 --resume --preds $A --gen-n 200 --gen-bs 8 *>> "$dir\stdout.log"
"TRAIN EXIT $LASTEXITCODE $(Get-Date -Format s)" | Out-File "$dir\overnight.log" -Append
if ($LASTEXITCODE -eq 0) {
    & $PY t1\eval_head2.py --run h2/q15b --emb *>> "$dir\eval.log"
    "EVAL EXIT $LASTEXITCODE $(Get-Date -Format s)" | Out-File "$dir\overnight.log" -Append
}
