#!/bin/bash
# Cloud-init user_data template for a one-shot sky130 PNR server (Hetzner). Filled in at creation time:
#   __REF__      branch holding the config (eda/pnr/__CONFIG__/config.mk)
#   __CONFIG__   config directory under eda/pnr/
#   __SWAP_GB__  swap file size (0 = none)
#   __TIMEOUT__  flow timeout in seconds (0 = no limit; founder rule 2026-12-01: no time limit)
#   __TRACE__    clock period in ns for traced power on the final netlist (ARGE-M3 method), 0 = skip
#   __AB_N__     0 = plain sha256d_miner; N > 0 = AsicBoost sha256d_miner_ab with N lanes (trace via eda/exp-ab1-tp)
# No credential of any kind is on the server: the repo is public, so it is cloned over HTTPS, and results are
# served read-only over HTTP (port 80, /pub only) for Claude to download and commit. Claude deletes the server via
# the API. The server never mines; it only runs OpenROAD-flow-scripts.
set -x
exec > /root/pnr_bootstrap.log 2>&1
export HOME=/root
mkdir -p /work/pub
( cd /work/pub && python3 -m http.server 80 ) &
if [ __SWAP_GB__ -gt 0 ]; then
  fallocate -l __SWAP_GB__G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
fi
apt-get update -q && apt-get install -y -q docker.io git
cd /work && git clone --depth 1 --branch __REF__ https://github.com/ramazannsavrann-jpg/savran-virtual-chip.git repo
IMG=openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510
docker pull $IMG
START=$(date -u +%FT%TZ)
RUN=/work/run___CONFIG__
D=/work/res/__CONFIG__
mkdir -p $D
progress() {
  NICK=$(ls $RUN/logs/sky130hd 2>/dev/null | head -1)
  { echo "start=$START"; echo "now=$(date -u +%FT%TZ)"; nproc; free -m; uptime;
    ls -la $RUN/logs/sky130hd/$NICK/base 2>/dev/null; echo; tail -25 /work/run.log; } > /work/pub/progress.tmp
  mv /work/pub/progress.tmp /work/pub/progress.txt
  # Partial results (reports + logs so far, small files only), so a stopped run still leaves its data behind.
  if [ -n "$NICK" ]; then
    tar -C $RUN -czf /work/pub/partial.tmp.tar.gz --exclude='*.odb' --exclude='*.v' --exclude='*.spef' --exclude='*.def' \
      reports/sky130hd/$NICK logs/sky130hd/$NICK 2>/dev/null && mv /work/pub/partial.tmp.tar.gz /work/pub/partial.tar.gz
  fi
}
( while sleep 120; do progress; done ) &
MON=$!
# Peak memory of the flow: sample used RAM + used swap every 30 s.
( while sleep 30; do free -m | awk '/Mem:/{m=$3}/Swap:/{s=$3}END{print m+s}'; done > /work/mem.txt ) &
MEM=$!
docker run --rm -v /work:/work $IMG bash -c \
  "cd /OpenROAD-flow-scripts/flow && timeout __TIMEOUT__ make DESIGN_CONFIG=/work/repo/eda/pnr/__CONFIG__/config.mk WORK_HOME=$RUN" \
  > /work/run.log 2>&1
RC=$?
kill $MON $MEM
progress
NICK=$(ls $RUN/logs/sky130hd | head -1)
cp -r $RUN/reports/sky130hd/$NICK/base/* $D/ 2>/dev/null
cp $RUN/logs/sky130hd/$NICK/base/*.log $D/ 2>/dev/null
R=$RUN/results/sky130hd/$NICK/base
for f in 6_final.v 6_final.sdc 6_final.spef; do [ -f $R/$f ] && gzip -c $R/$f > $D/$f.gz; done
tail -200 /work/run.log > $D/flow_tail.log
{ echo "start=$START"; echo "end=$(date -u +%FT%TZ)"; echo "exit=$RC"; echo "commit=$(git -C /work/repo rev-parse HEAD)"; echo "trace_ns=__TRACE__ ab_n=__AB_N__"; nproc;
  echo "max_used_plus_swap_MB=$(sort -n /work/mem.txt | tail -1)"; free -m; } > $D/run_info.txt
# Traced power on the placed design (ARGE-M3 method): zero-delay gate-level nonce scan of 6_final.v (Icarus) checked
# against the golden model, then OpenSTA with the flow SDC, propagated clock and extracted SPEF.
if [ "__TRACE__" != "0" ] && [ -f $R/6_final.v ] && [ -f $R/6_final.spef ]; then
  apt-get install -y -q iverilog yosys
  cd /work/repo
  python3 -c "import sys; sys.path.insert(0,'sha256-virtual-asic/synth'); import run_synth_sky130 as r; r.ensure_lib()"
  LIB=$HOME/.cache/savran/sky130_fd_sc_hd__tt_025C_1v80.lib
  mkdir -p eda/trace-power/out
  yosys -q -p "read_liberty -ignore_miss_func -ignore_miss_dir $LIB; proc; opt_clean; write_verilog -noattr eda/trace-power/out/cells_sim.v"
  TAG=pnr___CONFIG__
  if [ __AB_N__ -gt 0 ]; then
    TOP=sha256d_miner_ab
    python3 eda/exp-ab1-tp/run_trace_ab.py --net $R/6_final.v --n __AB_N__ --tag $TAG --period-ns __TRACE__ \
      --top $TOP --work /work/repo/eda/trace-power/out > $D/gate_sim_$TAG.log 2>&1
  else
    TOP=sha256d_miner
    python3 eda/trace-power/run_trace_power.py --net $R/6_final.v --tag $TAG --period-ns __TRACE__ > $D/gate_sim_$TAG.log 2>&1
  fi
  echo "gate_sim_exit=$?" >> $D/gate_sim_$TAG.log
  docker run --rm -v /work:/work -w /work/repo -e NET=$R/6_final.v -e SDC=$R/6_final.sdc -e SPEF=$R/6_final.spef \
    -e TOP=$TOP -e VCD=eda/trace-power/out/sim_$TAG/trace.vcd -e SCOPE=tb_gate/dut/u $IMG \
    /OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad -exit eda/trace-power/trace_power.tcl > $D/sta_trace_$TAG.log 2>&1
  python3 eda/trace-power/vcd_activity.py eda/trace-power/out/sim_$TAG/trace.vcd $(python3 -c "print(int(float(\"__TRACE__\")*1000))") > $D/activity_$TAG.log 2>&1
  echo "trace_end=$(date -u +%FT%TZ)" >> $D/run_info.txt
fi
find $D -size +150M -delete
tar -C /work/res -czf /work/pub/results.tar.gz __CONFIG__
echo "exit=$RC sha256=$(sha256sum /work/pub/results.tar.gz | cut -d" " -f1)" > /work/pub/DONE
