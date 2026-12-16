#!/bin/bash
# Cloud-init template: DSE-1 AsicBoost points + UTIL-1 global-route sweep on one Hetzner server. Filled at creation:
#   __REF__     branch to clone (needs chip-design-engine/ and eda/pnr/miner_ab_n4_t9_u*)
#   __POINTS__  space-separated DSE point groups, each a comma list fam:RPS:N, one group per parallel worker
#   __UTILS__   space-separated utilisation values for `make grt` (UTIL-1), run one after another
#   __SWAP_GB__ swap size
# No credential on the server: public repo over HTTPS, results served read-only over HTTP (/pub). Never mines.
set -x
exec > /root/dse_bootstrap.log 2>&1
export HOME=/root
mkdir -p /work/pub /work/out
( cd /work/pub && python3 -m http.server 80 ) &
if [ __SWAP_GB__ -gt 0 ]; then fallocate -l __SWAP_GB__G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile; fi
apt-get update -q && apt-get install -y -q docker.io git yosys iverilog verilator build-essential python3-pytest
verilator --version; g++ --version | head -1
cd /work && git clone --depth 1 --branch __REF__ https://github.com/ramazannsavrann-jpg/savran-virtual-chip.git repo
IMG=openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510
docker pull $IMG
cd /work/repo
python3 -c "import sys; sys.path.insert(0,'sha256-virtual-asic/synth'); import run_synth_sky130 as r; r.ensure_lib()"
LIB=$HOME/.cache/savran/sky130_fd_sc_hd__tt_025C_1v80.lib
mkdir -p eda/trace-power/out
yosys -q -p "read_liberty -ignore_miss_func -ignore_miss_dir $LIB; proc; opt_clean; write_verilog -noattr eda/trace-power/out/cells_sim.v"
publish() {
  { echo "now=$(date -u +%FT%TZ)"; uptime; free -m; grep -h '"id"' /work/out/dse_*.log 2>/dev/null; for u in __UTILS__; do echo "u$u: $(tail -1 /work/out/grt_u$u.log 2>/dev/null)"; done; } > /work/pub/progress.tmp
  mv /work/pub/progress.tmp /work/pub/progress.txt
  tar -C /work -czf /work/pub/partial.tmp.tar.gz out repo/chip-design-engine/design_memory.jsonl \
    $(cd /work && ls -d run_u*/reports run_u*/logs 2>/dev/null) 2>/dev/null && mv /work/pub/partial.tmp.tar.gz /work/pub/partial.tar.gz
}
( while sleep 120; do publish; done ) &
MON=$!
i=0; PIDS=""
for g in __POINTS__; do
  i=$((i+1)); DSE_OUT=/work/out/dse_w$i python3 chip-design-engine/dse_miner.py --points $g > /work/out/dse_w$i.log 2>&1 &
  PIDS="$PIDS $!"
done
( for u in __UTILS__; do
    docker run --rm -v /work/repo:/work/repo -v /work:/work $IMG bash -c \
      "cd /OpenROAD-flow-scripts/flow && make DESIGN_CONFIG=/work/repo/eda/pnr/miner_ab_n4_t9_u$u/config.mk WORK_HOME=/work/run_u$u grt" \
      > /work/out/grt_u$u.log 2>&1
    echo "exit=$?" >> /work/out/grt_u$u.log
  done ) &
GRT=$!
wait $PIDS $GRT
kill $MON; publish
cp /work/pub/partial.tar.gz /work/pub/results.tar.gz
echo "exit=0 sha256=$(sha256sum /work/pub/results.tar.gz | cut -d' ' -f1) commit=$(git -C /work/repo rev-parse HEAD)" > /work/pub/DONE
