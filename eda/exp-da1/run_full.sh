#!/bin/bash
# EXP-DA1 full miner synthesis, one job at a time (8 GB machine). Label SYNTH:sky130.
cd "$(dirname "$0")/../.."
for DA in 1 3 0; do
  for D in 5000 4800; do
    python3 sha256-virtual-asic/synth/run_synth_sky130.py --design miner_da --unroll $DA --set RPS=2 \
      --tag _rps2_da${DA}_d$D --target-ps $D > eda/exp-da1/logs/full_rps2_da${DA}_d$D.log 2>&1
    grep -q "delay=None" eda/exp-da1/logs/full_rps2_da${DA}_d$D.log || break   # retry other -D only if ABC timing failed
  done
done
echo ALLDONE >> eda/exp-da1/logs/done.txt
