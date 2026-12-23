#!/bin/bash
# One-time setup: Python tools in ~/.liors-editing/venv  (ffmpeg must be installed: brew install ffmpeg)
set -e
DIR="$(cd "$(dirname "$0")/.." && pwd)"
python3 -m venv ~/.liors-editing/venv
~/.liors-editing/venv/bin/pip install -q -r "$DIR/requirements.txt"
command -v ffmpeg >/dev/null || echo "!! ffmpeg missing: brew install ffmpeg"
echo "ready: ~/.liors-editing/venv/bin/python"
