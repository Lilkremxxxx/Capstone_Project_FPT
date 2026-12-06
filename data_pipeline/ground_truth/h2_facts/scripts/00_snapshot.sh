#!/bin/bash
# Snapshot finstar tables from the minipc DB into GroundTruth/data/snapshot_<date>/ (read-only).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
TAG="${1:-$(date +%Y%m%d)}"
REMOTE=/tmp/claude_gt_snapshot_$TAG
LOCAL="$HERE/data/snapshot_$TAG"

ssh -o BatchMode=yes minipc "mkdir -p $REMOTE"
scp -q "$HERE/scripts/00_export_snapshot.py" minipc:$REMOTE/
ssh -o BatchMode=yes minipc "cd $REMOTE && ~/FPT_Capstone/.venv/bin/python -I 00_export_snapshot.py $REMOTE/out"
mkdir -p "$LOCAL"
scp -q "minipc:$REMOTE/out/*" "$LOCAL/"
ssh -o BatchMode=yes minipc "rm -rf $REMOTE"
cd "$LOCAL" && python3 -c "
import json,hashlib
m=json.load(open('SNAPSHOT_MANIFEST.json'))
bad=[t for t,v in m['tables'].items() if hashlib.sha256(open(t+'.parquet','rb').read()).hexdigest()!=v['sha256']]
print('sha256 mismatch:',bad or 'none')"
echo "snapshot -> $LOCAL"
