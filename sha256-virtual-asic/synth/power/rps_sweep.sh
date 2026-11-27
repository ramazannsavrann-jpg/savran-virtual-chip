#!/bin/bash
# EXP-0011: Miner Core RPS (rounds per stage) sweep. For each RPS: Yosys sky130 netlist,
# vectorless OpenSTA power at 5 ns (energy/cycle), plus ABC area+delay via run_synth_sky130.py.
# Label: SYNTH:sky130 (tt_025C_1v80). Usage: bash rps_sweep.sh "1 2 3 4" [target_ps]
set -e
cd "$(dirname "$0")/../../.."
LIB_LOCAL=/root/.cache/savran/sky130_fd_sc_hd__tt_025C_1v80.lib
OUT=sha256-virtual-asic/synth/power/out
mkdir -p $OUT
for R in $1; do
  D=${2:-5000}
  sed "s#LIBPATH#$LIB_LOCAL#g; s#^synth -top#chparam -set RPS $R sha256d_miner\nsynth -top#; s#-D 5000#-D $D#; s#miner_netlist.v#miner_rps$R.v#; s#out/stat.txt#out/stat_rps$R.txt#" \
    sha256-virtual-asic/synth/power/synth_netlist.ys > /tmp/rps$R.ys
  yosys -q -s /tmp/rps$R.ys 2>/dev/null
  sed -i "1,5s#^module \\\\\$paramod[^ ]* (#module sha256d_miner (#" $OUT/miner_rps$R.v
  docker run --rm -v $PWD:/w -w /w -e NET=$OUT/miner_rps$R.v openroad/orfs:latest \
    /OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad -exit sha256-virtual-asic/synth/power/sta_power.tcl \
    > $OUT/sta_rps$R.log 2>&1 || true
  python3 sha256-virtual-asic/synth/run_synth_sky130.py --design miner --unroll $R --target-ps $D > $OUT/abc_rps$R.log 2>&1 || true
  echo "RPS=$R area=$(grep 'Chip area' $OUT/stat_rps$R.txt | awk '{print $NF}') ff=$(grep -c dfxtp $OUT/miner_rps$R.v) $(grep -E 'RESULT_|^Total' $OUT/sta_rps$R.log | awk '{print $1, $2, $5}' | tr '\n' ' ')"
done
