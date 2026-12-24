#!/usr/bin/env bash
# Install (first time only) and start CORDX:  bash run.sh
cd "$(dirname "$0")"
python3 -m pip install -q -r requirements.txt && python3 app.py
