#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
forma doctor

if [ "${1:-}" = "--ai" ]; then
    forma oneclick --yes --launch
fi
