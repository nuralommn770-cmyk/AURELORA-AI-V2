#!/data/data/com.termux/files/usr/bin/bash
# Registers AURELORA AI background reminder checks with Termux:API job scheduler.
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CHECKER="$SCRIPT_DIR/background_check.py"

if ! command -v termux-job-scheduler >/dev/null 2>&1; then
  echo "Termux:API not installed. Install the Termux:API app and run: pkg install termux-api"
  exit 1
fi

termux-job-scheduler --cancel --job-id 7701 >/dev/null 2>&1 || true
termux-job-scheduler \
  --script "$CHECKER" \
  --job-id 7701 \
  --period-ms 900000 \
  --persisted true

echo "Registered AURELORA background reminder check (every 15 min, job ID 7701)."
