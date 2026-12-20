#!/bin/bash
set -eu
cd "$(dirname "$0")"
umask 077
PY=.venv/bin/python
if [ ! -x "$PY" ]; then PY=python3; fi
"$PY" app/offline_history.py test
"$PY" -c 'import streamlit' || { echo 'Use the original project folder with Streamlit installed.'; exit 1; }
"$PY" app/offline_history.py watch &
watcher=$!
trap 'kill "$watcher" 2>/dev/null || true' EXIT
"$PY" -m streamlit run app/offline_dashboard.py --server.address 127.0.0.1 --browser.serverAddress localhost --browser.gatherUsageStats false --server.maxUploadSize 32
