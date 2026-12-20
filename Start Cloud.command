#!/bin/bash
set -eu
cd "$(dirname "$0")"
umask 077
if [ ! -x .venv/bin/python ]; then python3 -m venv .venv; fi
py=.venv/bin/python
"$py" -c 'import boto3, streamlit' 2>/dev/null || "$py" -m pip install -r requirements-cloud.txt
if [ -z "${DEADLINE_RESCUE_BUCKET:-}" ]; then
    read -r -p "S3 bucket name: " DEADLINE_RESCUE_BUCKET
    export DEADLINE_RESCUE_BUCKET
fi
[ -n "$DEADLINE_RESCUE_BUCKET" ] || exit 1
read -r -p "Upload new and changed files from submissions/AutoBackup to S3 every 30 seconds? [y/N] " answer
if [[ "$answer" == y || "$answer" == Y ]]; then
    "$py" app/cloud_backup.py &
    watcher=$!
    trap 'kill "$watcher" 2>/dev/null || true' EXIT
fi
"$py" -m streamlit run app/dashboard.py --server.address localhost --browser.gatherUsageStats false
