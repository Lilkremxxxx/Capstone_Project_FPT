#!/usr/bin/env bash

# ==============================================================================
# Capstone Project FPT - Vietnam Equities Daily Crawler Launcher
# Automated Daily Data Collection for:
# - Modality 1: Time Series (Stock OHLCV with price bounds & VNINDEX)
# - Modality 2: Financial Reports Quarterly & Fundamentals (MD&A Text)
# - Modality 3: ESG Metrics Yearly (E, S, G, CO2, VNSI)
# ==============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CRAWLER_DIR="$SCRIPT_DIR/crawler_Data"
LOG_FILE="$CRAWLER_DIR/crawl_daily.log"

# Select Python environment
if [ -f "$SCRIPT_DIR/.venv/bin/python" ]; then
    PYTHON_CMD="$SCRIPT_DIR/.venv/bin/python"
elif command -v python3 &>/dev/null; then
    PYTHON_CMD="python3"
else
    PYTHON_CMD="python"
fi

show_help() {
    echo "Usage: ./run_daily_crawl.sh [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  (no args)             Run standard daily incremental crawl"
    echo "  --full                Run full historical data backfill"
    echo "  --date YYYY-MM-DD     Crawl data targeting a specific trading date"
    echo "  --status              Display latest dataset stats and log summary"
    echo "  --install-cron        Install automated daily crontab (15:15 Mon-Fri)"
    echo "  --uninstall-cron      Remove the automated daily crontab"
    echo "  --help                Show this help message"
    echo ""
    exit 0
}

show_status() {
    echo "============================================================"
    echo "           CRAWLER DATASETS & EXECUTION STATUS"
    echo "============================================================"
    echo "Target directory: $CRAWLER_DIR"
    echo ""
    echo "[Dataset Files]:"
    if [ -d "$CRAWLER_DIR" ]; then
        ls -lh "$CRAWLER_DIR"/*.csv "$CRAWLER_DIR"/*.sqlite 2>/dev/null || echo "No data files found."
    fi
    echo ""
    echo "[Latest 15 Log Entries]:"
    if [ -f "$LOG_FILE" ]; then
        tail -n 15 "$LOG_FILE"
    else
        echo "No log file yet ($LOG_FILE)."
    fi
    echo "============================================================"
    exit 0
}

install_cron() {
    CRON_CMD="15 15 * * 1-5 /bin/bash $SCRIPT_DIR/run_daily_crawl.sh >> $LOG_FILE 2>&1"
    # Read existing crontab
    CURRENT_CRON=$(crontab -l 2>/dev/null || true)
    if echo "$CURRENT_CRON" | grep -Fq "run_daily_crawl.sh"; then
        echo "✔ Daily cron job is already installed:"
        crontab -l | grep "run_daily_crawl.sh"
    else
        (echo "$CURRENT_CRON"; echo "$CRON_CMD") | crontab -
        echo "✔ Successfully scheduled daily crawl at 15:15 (Monday to Friday, VN Time)!"
        echo "  Job entry: $CRON_CMD"
    fi
    exit 0
}

uninstall_cron() {
    CURRENT_CRON=$(crontab -l 2>/dev/null || true)
    if echo "$CURRENT_CRON" | grep -Fq "run_daily_crawl.sh"; then
        echo "$CURRENT_CRON" | grep -Fv "run_daily_crawl.sh" | crontab -
        echo "✔ Removed daily crawl cron job from crontab."
    else
        echo "✔ No cron job was registered."
    fi
    exit 0
}

# Handle command line flags
MODE="daily"
TARGET_DATE=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --full)
            MODE="full"
            shift
            ;;
        --date)
            TARGET_DATE="$2"
            shift 2
            ;;
        --status)
            show_status
            ;;
        --install-cron)
            install_cron
            ;;
        --uninstall-cron)
            uninstall_cron
            ;;
        --help|-h)
            show_help
            ;;
        *)
            echo "Unknown argument: $1"
            show_help
            ;;
    esac
done

# Prepare arguments for python crawler
EXTRA_ARGS="--mode $MODE"
if [ -n "$TARGET_DATE" ]; then
    EXTRA_ARGS="$EXTRA_ARGS --date $TARGET_DATE"
fi

TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

echo "============================================================" | tee -a "$LOG_FILE"
echo "  STARTING DAILY DATA CRAWL: $TIMESTAMP" | tee -a "$LOG_FILE"
echo "  Mode: $MODE | Python: $PYTHON_CMD" | tee -a "$LOG_FILE"
echo "============================================================" | tee -a "$LOG_FILE"

# Execute Python crawler
$PYTHON_CMD "$CRAWLER_DIR/crawler.py" $EXTRA_ARGS 2>&1 | tee -a "$LOG_FILE"

END_TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')
echo "" | tee -a "$LOG_FILE"
echo "✔ Daily Crawl Finished at $END_TIMESTAMP" | tee -a "$LOG_FILE"
echo "============================================================" | tee -a "$LOG_FILE"
