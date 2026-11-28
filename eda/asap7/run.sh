#!/bin/bash
# Usage (inside openroad/orfs container, repo mounted read-only at /work/repo, writable /work):
#   CORNER=TC bash /work/repo/eda/asap7/run.sh slice_pc slice_base miner_rps2
# CORNER: BC (ORFS default, FF libs 0.77 V), TC (typical, TT libs 0.70 V; fair vs sky130 tt_025C_1v80), WC (SS).
CORNER=${CORNER:-TC}
cd /OpenROAD-flow-scripts/flow
for d in "$@"; do
  timeout 14400 make CORNER=$CORNER DESIGN_CONFIG=/work/repo/eda/asap7/$d/config.mk WORK_HOME=/work/run_${d}_$CORNER > /work/run_${d}_$CORNER.log 2>&1
  echo "$d $CORNER exit $?" >> /work/status.txt
done
