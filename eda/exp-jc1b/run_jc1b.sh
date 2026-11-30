#!/bin/bash
# EXP-JC1b measurement (2026-11-29 nightly loop). Same pre-buffer ABC command as EXP-JC1 for base / jc (HKFIX=1) / jcb (HKFIX=0),
# then a sky130 cell-mapped stat (abc -D 5000, same as synth_netlist.ys). Run sequentially (7 GB RAM). Usage: bash run_jc1b.sh <workdir>
set -e
W=${1:-/tmp/jc1b}; mkdir -p $W
R=$(cd "$(dirname "$0")/../.." && pwd); cd $R
LIB=/root/.cache/savran/sky130_fd_sc_hd__tt_025C_1v80.lib
M=sha256-virtual-asic/rtl/sha256d_miner.sv; J=sha256-virtual-asic/rtl/sha256d_miner_jc.sv
for d in base jc jcb; do
  case $d in
    base) F="$M"; T=sha256d_miner; P="chparam -set RPS 1 $T";;
    jc)   F="$M $J"; T=sha256d_miner_jc; P="chparam -set RPS 1 -set HKFIX 1 $T";;
    jcb)  F="$M $J"; T=sha256d_miner_jc; P="chparam -set RPS 1 -set HKFIX 0 $T";;
  esac
  yosys -q -p "read_verilog -sv $F; $P; synth -top $T -flatten; dffunmap; opt_clean -purge; write_blif -gates $W/t_$d.blif; \
    dfflibmap -liberty $LIB; abc -liberty $LIB -D 5000; opt_clean; tee -o $W/stat_$d.txt stat -liberty $LIB" > $W/yosys_$d.log 2>&1
  (cd $W && yosys-abc -c "read_lib -w $LIB; read_blif t_$d.blif; strash; map -D 5000; print_stats" > abc_map_prebuffer_$d.log 2>&1)
  grep -h "delay =" $W/abc_map_prebuffer_$d.log
  rm -f $W/t_$d.blif
done
echo ALLDONE
