#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/check.py
.venv/bin/python -m unittest discover -s tests
if [ "${1:-}" != "--dxf-only" ]; then
  if [ -z "${DWG2DXF:-}" ] && ! command -v dwg2dxf >/dev/null && command -v brew >/dev/null; then
    brew install libredwg
  fi
  .venv/bin/python scripts/dwg_convert.py
fi
