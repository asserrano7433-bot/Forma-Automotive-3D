#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/python -m unittest test_materials -v
printf '\nActivate with: source .venv/bin/activate\n'
