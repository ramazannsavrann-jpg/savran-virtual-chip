#!/bin/bash
# ARGE-M2 end to end for one RPS value. Usage (repo root): bash eda/trace-power/reproduce.sh 2
# Needs: yosys 0.33, iverilog, docker (pinned ORFS image below), ~1 GB disk per VCD.
set -e
R=${1:?RPS}
cd "$(dirname "$0")/../.."
python3 -c "import sys; sys.path.insert(0,'sha256-virtual-asic/synth'); import run_synth_sky130 as r; r.ensure_lib()"
LIB=$HOME/.cache/savran/sky130_fd_sc_hd__tt_025C_1v80.lib
IMG=openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510
O=eda/trace-power/out; mkdir -p $O
# RPS is set with chparam, as in sha256-virtual-asic/synth/power/rps_sweep.sh
sed "s#LIBPATH#$LIB#g; s#^synth -top#chparam -set RPS $R sha256d_miner\nsynth -top#; \
     s#sha256-virtual-asic/synth/power/out/miner_netlist.v#$O/miner_rps$R.v#; \
     s#sha256-virtual-asic/synth/power/out/stat.txt#$O/stat_rps$R.txt#" \
  sha256-virtual-asic/synth/power/synth_netlist.ys > /tmp/tp$R.ys
yosys -q -s /tmp/tp$R.ys
yosys -q -p "read_liberty -ignore_miss_func -ignore_miss_dir $LIB; proc; opt_clean; write_verilog -noattr $O/cells_sim.v"
# default --start = genesis nonce - 200, --fill 200, --win 150
python3 eda/trace-power/run_trace_power.py --net $O/miner_rps$R.v --tag rps$R
docker run --rm -v $PWD:/w -w /w -e NET=$O/miner_rps$R.v -e VCD=$O/sim_rps$R/trace.vcd -e SCOPE=tb_gate/dut/u $IMG \
  /OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad -exit eda/trace-power/trace_power.tcl | tee eda/trace-power/logs/sta_trace_rps$R.log
python3 eda/trace-power/vcd_activity.py $O/sim_rps$R/trace.vcd | tee eda/trace-power/logs/activity_rps$R.log
