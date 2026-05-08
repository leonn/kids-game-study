#!/usr/bin/env bash
# Small launcher: ensures pgzero is installed and runs the game using pgzrun
PYTHON=${PYTHON:-$(which python3)}

if $PYTHON -c "import importlib.util,sys; sys.exit(0 if importlib.util.find_spec('pgzero') else 1)"; then
  echo "pgzero is available"
else
  echo "pgzero not found; installing into user site-packages..."
  $PYTHON -m pip install --user pgzero || { echo "pip install failed, please install pgzero manually."; exit 1; }
fi

# Use pgzrun script if present, otherwise use python -m pgzero
if command -v pgzrun >/dev/null 2>&1; then
  pgzrun "$(dirname "$0")/kraken.py"
else
  $PYTHON -m pgzero "$(dirname "$0")/kraken.py"
fi
