# Run the 14:46 intraday snapshot. Used by Task Scheduler (see README.md).
& "C:/Users/NhatBang/.conda/envs/finstar/python.exe" "$PSScriptRoot\snapshot_1445.py" *>> "$PSScriptRoot\snapshot_stdout.log"
exit $LASTEXITCODE
