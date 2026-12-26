#!/bin/bash
cd "$(dirname "$0")" || exit 1
if [ ! -x .venv/bin/python ]; then bash install.sh || exit 1; fi
.venv/bin/python -m visual
