#!/bin/sh
# Rebuild the UI, apply migrations, restart the production units, check health. No git pull: the parent repo is the source.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
free -m | awk 'NR==2 && $7 < 1500 {print "warning: only " $7 " MB available; the UI build needs ~1.5 GB"}'
(cd "$root/BE" && uv sync --frozen --group worker && uv run alembic upgrade head)
(cd "$root/FE" && pnpm install --frozen-lockfile && NODE_OPTIONS=--max-old-space-size=2048 pnpm build)
systemctl --user restart finstar-console finstar-console-tailscale finstar-console-worker finstar-console-mlops
sleep 3
curl -fsS http://127.0.0.1:8940/api/v1/health/live && echo " ok"
