#!/usr/bin/env bash
set -eu
ENV="${FORMA_ENV:-$HOME/forma-env}"
PY="$ENV/bin/python"
if ! "$PY" --version >/dev/null 2>&1; then
  BASE=""
  for p in python3.11 python3.12 python3.13 python3; do
    if command -v "$p" >/dev/null 2>&1; then BASE="$(command -v "$p")"; break; fi
  done
  if [ -z "$BASE" ]; then echo "Install Python 3.11 first."; exit 1; fi
  if [ -e "$ENV" ]; then mv "$ENV" "$ENV.backup-$(date +%s)"; fi
  "$BASE" -m venv "$ENV"
fi
"$PY" -m pip install --upgrade "forma-automotive-3d[web] @ git+https://github.com/asserrano7433-bot/Forma-Automotive-3D.git@release/v5"
"$PY" -m pip check
"$PY" -m unified oneclick --yes
"$PY" -m launcher
