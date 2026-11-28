#!/bin/bash
# EXP-DA1b: traced power (ARGE-M2 flow, unchanged) for the DA=0/1/3 RPS=2 netlists from eda/exp-da1/sta/net_da*.ys.
# Usage (repo root): bash eda/exp-da1/trace/run_trace.sh <netlist dir> "3 0 1"
set -e
ND=${1:?netlist dir}; LIST=${2:-"3 0 1"}
cd "$(dirname "$0")/../../.."
LIB=$HOME/.cache/savran/sky130_fd_sc_hd__tt_025C_1v80.lib
IMG=openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510
O=eda/trace-power/out; L=eda/exp-da1/trace; mkdir -p $O
[ -s $O/cells_sim.v ] || yosys -q -p "read_liberty -ignore_miss_func -ignore_miss_dir $LIB; proc; opt_clean; write_verilog -noattr $O/cells_sim.v"
for DA in $LIST; do
  T=da${DA}_rps2
  [ -s $O/sim_$T/trace.vcd ] || python3 eda/trace-power/run_trace_power.py --net $ND/net_da$DA.v --tag $T | tee $L/gate_sim_$T.log
  docker run --rm -v $PWD:/w -v $ND:$ND -w /w -e NET=$ND/net_da$DA.v -e VCD=$O/sim_$T/trace.vcd -e SCOPE=tb_gate/dut/u $IMG \
    /OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad -exit eda/trace-power/trace_power.tcl > $L/sta_trace_$T.log 2>&1
  python3 eda/trace-power/vcd_activity.py $O/sim_$T/trace.vcd > $L/activity_$T.log
  rm -f $O/sim_$T/trace.vcd
done
echo ALLDONE > $L/done.txt
