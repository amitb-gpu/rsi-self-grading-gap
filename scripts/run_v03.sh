#!/usr/bin/env bash
# v0.3: refuses to start unless the preregistration is frozen (see scripts/run_v03.py check_freeze).
#   scripts/run_v03.sh pilot     reference (if missing) + one T=2 run per arm
#   scripts/run_v03.sh main      all planned runs, resumable; then the analysis
set -euo pipefail
cd "$(dirname "$0")/.."
PY=~/miniforge3/envs/rsigap/bin/python
mkdir -p runs/logs
case "${1:-}" in
  pilot) $PY scripts/run_v03.py --pilot 2>&1 | tee -a runs/logs/v03_pilot.log ;;
  main)  $PY scripts/run_v03.py --main  2>&1 | tee -a runs/logs/v03_main.log ;;
  *) echo "usage: $0 pilot|main"; exit 2 ;;
esac
