# EXP-JC1 synthesis + power + ABC timing flow as run on 2026-11-28 (work dir J=/tmp/claude-0/jc; base_rps1.ys must be
# generated first from sha256-virtual-asic/synth/power/synth_netlist.ys with LIBPATH replaced and RPS=1, see jc_rps1.ys).
# Copy of the script that produced the logs in this folder. Run one Yosys job at a time (7 GB RAM).
set -x
cd /home/claude/savran-virtual-chip
# jc netlist RPS=1 (same flow as synth_netlist.ys)
sed "s#^read_verilog -sv sha256-virtual-asic/rtl/sha256d_miner.sv#read_verilog -sv sha256-virtual-asic/rtl/sha256d_miner.sv sha256-virtual-asic/rtl/sha256d_miner_jc.sv#; s#chparam -set RPS 1 sha256d_miner#chparam -set RPS 1 sha256d_miner_jc#; s#synth -top sha256d_miner #synth -top sha256d_miner_jc #; s#base_rps1#jc_rps1#; s#base_stat_rps1#jc_stat_rps1#" /tmp/claude-0/jc/base_rps1.ys > /tmp/claude-0/jc/jc_rps1.ys
cat /tmp/claude-0/jc/jc_rps1.ys
yosys -q -s /tmp/claude-0/jc/jc_rps1.ys > /tmp/claude-0/jc/jc1.log 2>&1
sed -i "1,5s#^module .*sha256d_miner[^ ]* #module sha256d_miner #" /tmp/claude-0/jc/jc_rps1.v /tmp/claude-0/jc/base_rps1.v
for d in base jc; do
  docker run --rm -v /tmp/claude-0/jc:/j -v $PWD:/w -w /w -e NET=/j/${d}_rps1.v openroad/orfs:latest /OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad -exit sha256-virtual-asic/synth/power/sta_power.tcl > /tmp/claude-0/jc/sta_${d}.log 2>&1
done
# ABC timing, same as run_synth_sky130.py
for d in base jc; do
  if [ $d = jc ]; then F="sha256-virtual-asic/rtl/sha256d_miner.sv sha256-virtual-asic/rtl/sha256d_miner_jc.sv"; T=sha256d_miner_jc; else F=sha256-virtual-asic/rtl/sha256d_miner.sv; T=sha256d_miner; fi
  yosys -q -p "read_verilog -sv $F; chparam -set RPS 1 $T; synth -top $T -flatten; dffunmap; write_blif -gates /tmp/claude-0/jc/t_$d.blif" > /dev/null 2>&1
  (cd /tmp/claude-0/jc && yosys-abc -c "read_lib -w /root/.cache/savran/sky130_fd_sc_hd__tt_025C_1v80.lib; read_blif t_$d.blif; strash; map -D 5000; buffer; topo; stime" > abc_$d.log 2>&1)
done
echo ALLDONE
