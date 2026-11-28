#!/bin/bash
# EXP-DA1 slice PPA. usage: run_slice.sh R DA D_ps
# Same method as synth/run_synth_sky130.py: area from Yosys+ABC mapping, delay from
# ABC `strash; map -D; buffer; topo; stime` on the unmapped netlist. Label SYNTH:sky130 (no wires).
set -e
R=$1; DA=$2; D=$3; LIB=$HOME/.cache/savran/sky130_fd_sc_hd__tt_025C_1v80.lib
HERE=$(cd $(dirname $0) && pwd); RTL=$HERE/../../sha256-virtual-asic/rtl/sha256d_miner_da.sv
W=$(mktemp -d); cd $W
HEAD="read_verilog -sv $RTL $HERE/slice_da.sv
chparam -set R $R -set DA $DA slice_da
synth -top slice_da -flatten"
printf "%s\ndfflibmap -liberty %s\nabc -liberty %s -D %s\nopt_clean\ntee -o stat.txt stat -liberty %s\n" "$HEAD" $LIB $LIB $D $LIB > s.ys
printf "%s\ndffunmap\nwrite_blif -gates t.blif\n" "$HEAD" > t.ys
yosys -q s.ys >/dev/null 2>&1; yosys -q t.ys >/dev/null 2>&1
AREA=$(grep "Chip area" stat.txt | awk '{print $NF}')
FF=$(grep "dfxtp" stat.txt | awk '{s+=$2} END{print s}')
ST=$(yosys-abc -c "read_lib -w $LIB; read_blif t.blif; strash; map -D $D; buffer; topo; stime" 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep "Delay =" | tail -1)
DEL=$(echo "$ST" | grep -o "Delay = *[0-9.]*" | grep -o "[0-9.]*$")
CA=$(echo "$ST" | grep -o "Area = *[0-9.]*" | grep -o "[0-9.]*$")
# ABC comb. area (same mapping as the delay) + FF area (dfxtp_1 = 20.0192 um2)
TOT=$(python3 -c "print(round($CA + $FF*20.0192, 1))")
echo "R=$R DA=$DA D=$D yosys_area_um2=$AREA ff=$FF abc_comb_area_um2=$CA abc_total_area_um2=$TOT delay_ps=$DEL"
cd /; rm -rf $W
