# Một lượt trên PC1: lấy stage.parquet (minipc đã crawl + LLM lúc 19:00) → embed, gom cụm, đẩy DB → báo minipc các bài đã xong.
# Task FinSTAR_NewsDaily gọi file này. Chạy tay được bất cứ lúc nào: pwsh -File chay_news.ps1
Set-Location "$PSScriptRoot\News\daily"
$env:PYTHONUTF8 = "1"; $env:PYTHONIOENCODING = "utf-8"
$Py = "$PSScriptRoot\.venv\Scripts\python.exe"
$R = "FPT_Capstone/news_daily_pc1/News/daily"
$log = "$PSScriptRoot\chay_news.log"
function say($m) { "$(Get-Date -Format s) $m" | Out-File $log -Append -Encoding utf8 }
say "bắt đầu"
scp -q "minipc:$R/state/stage.parquet" "state/stage.parquet.tmp"
if ($LASTEXITCODE -ne 0) { say "lỗi tải stage.parquet"; exit 1 }
Move-Item -Force "state/stage.parquet.tmp" "state/stage.parquet"
& $Py run_daily.py --skip-stage-a *>> $log
if ($LASTEXITCODE -ne 0) { say "lỗi xử lý"; exit 1 }
# Lỗi ở bước này không mất gì: bài giữ llm_done, lượt sau xử lý lại, DB upsert theo article_id.
& $Py -c "import pandas as pd; d = pd.read_parquet('state/stage.parquet'); print('\n'.join(map(str, d.loc[d.stage_status == 'processed', 'article_id'].unique())))" |
    ssh -o BatchMode=yes minipc "cd $R && ~/FPT_Capstone/.venv/bin/python mark_processed.py" *>> $log
if ($LASTEXITCODE -ne 0) { say "lỗi báo minipc"; exit 1 }
say "xong"
