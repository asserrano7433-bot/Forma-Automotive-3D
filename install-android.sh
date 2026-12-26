#!/data/data/com.termux/files/usr/bin/bash
set -eu
cd "$(dirname "$0")"
pkg install python python-numpy
python -m venv --system-site-packages .venv
. .venv/bin/activate
python -m pip install .
forma doctor
