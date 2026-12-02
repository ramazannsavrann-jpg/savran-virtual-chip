#!/bin/bash
# VDD-1: rebuild the corner libraries from pinned SkyWater sources and run the STA sweep on one placed design.
# Usage (repo root): bash eda/vdd/run_sweep.sh <dir with 6_final.v/.sdc/.spef> <tag> [vcd]
# Needs git, python3, docker. Outputs eda/vdd/logs/sta_<tag>_<corner>.log (RESULT_* lines, power tables).
set -eu
SKY_COMMIT=ac7fb61f06e6470b94e8afdf7c25268f62fbd7b1   # google/skywater-pdk-libs-sky130_fd_sc_hd, used for VDD-1
IMG=openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510
CORNERS="tt_025C_1v80 ss_n40C_1v76 ss_n40C_1v44 ss_n40C_1v40 ss_n40C_1v35 ss_n40C_1v28"
D=$(cd "$1" && pwd); TAG=$2; VCD=${3:+$(cd "$(dirname "$3")" && pwd)/$(basename "$3")}
R=$(pwd); W=${VDD_WORK:-$HOME/.cache/savran/vdd}; mkdir -p $W/libs eda/vdd/logs
if [ ! -d $W/hd ]; then
  git clone -q --filter=blob:none --no-checkout https://github.com/google/skywater-pdk-libs-sky130_fd_sc_hd.git $W/hd
fi
P="/timing/sky130_fd_sc_hd__common.lib.json"; for c in $CORNERS; do P="$P /timing/sky130_fd_sc_hd__$c.lib.json /cells/*/*__$c.lib.json"; done
(cd $W/hd && git checkout -q $SKY_COMMIT && git sparse-checkout set --no-cone $P && git checkout -q $SKY_COMMIT)
for c in $CORNERS; do [ -f $W/libs/$c.lib ] || python3 eda/vdd/json2lib.py $W/hd $c $W/libs/$c.lib; done
for c in $CORNERS; do
  docker run --rm -v $R:$R -v $D:$D -v $W:$W ${VCD:+-v $(dirname $VCD):$(dirname $VCD)} -w $R \
    -e LIB=$W/libs/$c.lib -e NET=$D/6_final.v -e SDC=$D/6_final.sdc -e SPEF=$D/6_final.spef \
    ${VCD:+-e VCD=$VCD -e SCOPE=tb_gate/dut/u} $IMG \
    /OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad -exit eda/vdd/sta_corner.tcl \
    | grep -E "RESULT|^(Group|Sequential|Combinational|Clock|Macro|Pad|Total) |^-+$" > eda/vdd/logs/sta_${TAG}_$c.log || true
done
