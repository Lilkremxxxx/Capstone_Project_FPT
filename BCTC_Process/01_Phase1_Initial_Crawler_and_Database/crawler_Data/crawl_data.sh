#!/usr/bin/env bash

# Convenience proxy script inside crawler_Data pointing to root run_daily_crawl.sh
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"

exec /bin/bash "$ROOT_DIR/run_daily_crawl.sh" "$@"
