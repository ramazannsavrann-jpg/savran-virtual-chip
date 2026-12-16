#!/bin/bash
# DSE-1: traced SYNTH:sky130 energy of one Miner Core design point (ARGE-M2 method: Yosys netlist, gate-level nonce scan
# in Icarus checked against the golden model, OpenSTA with the VCD at a 5 ns clock, tt_025C_1v80).
# Usage (repo root): bash chip-design-engine/eval_traced.sh <miner|ab> <RPS> <N>   (N = 1 for miner)
# Prints "TRACED_POWER_W <w>" and "GATE_OK <0|1>". Needs yosys 0.33, iverilog, docker (pinned ORFS image).
set -e
F=$1; R=$2; N=$3
cd "$(dirname "$0")/.."
python3 -c "import sys; sys.path.insert(0,'sha256-virtual-asic/synth'); import run_synth_sky130 as r; r.ensure_lib()" > /dev/null
LIB=$HOME/.cache/savran/sky130_fd_sc_hd__tt_025C_1v80.lib
IMG=openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510
O=${DSE_OUT:-/tmp/dse1}; mkdir -p $O; TAG=${F}_r${R}_n${N}; NET=$O/net_$TAG.v
if [ "$F" = miner ]; then
  sed "s#LIBPATH#$LIB#g; s#^synth -top#chparam -set RPS $R sha256d_miner\nsynth -top#; \
       s#sha256-virtual-asic/synth/power/out/miner_netlist.v#$NET#; s#sha256-virtual-asic/synth/power/out/stat.txt#$O/stat_$TAG.txt#" \
    sha256-virtual-asic/synth/power/synth_netlist.ys > $O/$TAG.ys
else
  sed "s#LIBPATH#$LIB#g; s#NVAL#$N#g; s#-set RPS 2#-set RPS $R#; s#/tmp/ab1tp/net_ab_n$N.v#$NET#; \
       s#eda/exp-ab1-tp/stat_ab_n$N.txt#$O/stat_$TAG.txt#" eda/exp-ab1-tp/net_ab.ys > $O/$TAG.ys
fi
grep -q "$NET" $O/$TAG.ys || { echo "netlist path not substituted"; exit 2; }
# Reuse an existing netlist (e.g. synthesised by an earlier run) so only simulation + power are repeated.
if [ -s "$NET" ] && [ -n "${REUSE_NET:-}" ]; then echo "REUSED_NETLIST $NET"; else yosys -q -s $O/$TAG.ys; fi
[ -f eda/trace-power/out/cells_sim.v ] || { mkdir -p eda/trace-power/out; yosys -q -p "read_liberty -ignore_miss_func -ignore_miss_dir $LIB; proc; opt_clean; write_verilog -noattr eda/trace-power/out/cells_sim.v"; }
if [ "$F" = miner ]; then
  python3 eda/trace-power/run_trace_power.py --net $NET --tag dse_$TAG > $O/gate_$TAG.log 2>&1 && G=1 || G=0
  VCD=$PWD/eda/trace-power/out/sim_dse_$TAG/trace.vcd   # absolute path in both branches
else
  python3 eda/exp-ab1-tp/run_trace_ab.py --net $NET --n $N --tag dse_$TAG --work $O > $O/gate_$TAG.log 2>&1 && G=1 || G=0
  VCD=$O/sim_dse_$TAG/trace.vcd
fi
echo "GATE_OK $G"
docker run --rm -v $PWD:$PWD -v $O:$O -w $PWD -e NET=$NET -e VCD=$VCD -e SCOPE=tb_gate/dut/u $IMG \
  /OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad -exit eda/trace-power/trace_power.tcl > $O/sta_$TAG.log 2>&1 || true
P=$(awk '/RESULT_TRACED/{f=1} f&&/^Total/{print $5; exit}' $O/sta_$TAG.log)
echo "TRACED_POWER_W ${P:-none}"
rm -f $VCD 2>/dev/null || true   # VCDs are GB-sized; power is already in sta_$TAG.log
