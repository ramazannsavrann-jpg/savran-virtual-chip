#!/usr/bin/env bash
# Run the engine v2 search on any Linux machine (local, a server, or a CI runner). No language model is used.
#   ./run_search.sh HOURS WORKERS        e.g. ./run_search.sh 5 3      (HOURS=0: until stopped)
# Results append to memory/designs/run-<time>.jsonl (one file per run); memory/REPORT.md is rewritten every 10 evaluations.
set -euo pipefail
cd "$(dirname "$0")"
HOURS="${1:-1}"
WORKERS="${2:-$(( $(nproc) > 1 ? $(nproc) - 1 : 1 ))}"
if ! command -v yosys >/dev/null || ! command -v iverilog >/dev/null; then
  sudo apt-get update -qq && sudo apt-get install -y -qq yosys iverilog
fi
python3 -c "import numpy" 2>/dev/null || pip install -q numpy
exec python3 engine.py --hours "$HOURS" --workers "$WORKERS" --timeout 900 --max-lanes 16
