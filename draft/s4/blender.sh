#!/usr/bin/env bash
set -euo pipefail
scratch="$PWD/draft/local/scratch"
export LD_LIBRARY_PATH="$scratch/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"
export BLENDER_USER_CONFIG="$PWD/draft/local/s4/blender_config"
export OMP_NUM_THREADS="${BLENDER_THREADS:-5}"
export PYTHONDONTWRITEBYTECODE=1
exec "$scratch/blender-4.3.2-linux-x64/blender" -b --factory-startup -t "$OMP_NUM_THREADS" --python-exit-code 2 -P draft/s4/scene.py -- "$@"
