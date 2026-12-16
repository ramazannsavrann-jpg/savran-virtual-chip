#!/bin/bash
# Cloud-init template: traced SYNTH power for DSE points whose netlists already exist (no re-synthesis).
#   __REF__      branch with the code (chip-design-engine/eval_traced.sh)
#   __NETREF__   branch holding gzipped netlists net_<fam>_r<RPS>_n<N>.v.gz
#   __POINTS__   space-separated groups (one per parallel worker), each a comma list fam:RPS:N
#   __SWAP_GB__  swap size
# No credential on the server; results served read-only over HTTP (/pub). Never mines.
set -x
exec > /root/trace_bootstrap.log 2>&1
export HOME=/root
mkdir -p /work/pub /work/out
( cd /work/pub && python3 -m http.server 80 ) &
if [ __SWAP_GB__ -gt 0 ]; then fallocate -l __SWAP_GB__G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile; fi
apt-get update -q && apt-get install -y -q docker.io git yosys iverilog build-essential
cd /work && git clone --depth 1 --branch __REF__ https://github.com/ramazannsavrann-jpg/savran-virtual-chip.git repo
git clone --depth 1 --branch __NETREF__ https://github.com/ramazannsavrann-jpg/savran-virtual-chip.git nets
IMG=openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510
docker pull $IMG
cd /work/repo
python3 -c "import sys; sys.path.insert(0,'sha256-virtual-asic/synth'); import run_synth_sky130 as r; r.ensure_lib()"
LIB=$HOME/.cache/savran/sky130_fd_sc_hd__tt_025C_1v80.lib
mkdir -p eda/trace-power/out
yosys -q -p "read_liberty -ignore_miss_func -ignore_miss_dir $LIB; proc; opt_clean; write_verilog -noattr eda/trace-power/out/cells_sim.v"
publish() {
  { echo "now=$(date -u +%FT%TZ)"; uptime; free -m; grep -h "TRACED_POWER_W\|GATE_OK\|POINT" /work/out/w*.log 2>/dev/null; } > /work/pub/progress.tmp
  mv /work/pub/progress.tmp /work/pub/progress.txt
  tar -C /work -czf /work/pub/partial.tmp.tar.gz --exclude='*.vcd' --exclude='*.vvp' --exclude='net_*.v' out && mv /work/pub/partial.tmp.tar.gz /work/pub/partial.tar.gz
}
( while sleep 120; do publish; done ) &
MON=$!
i=0; PIDS=""
for g in __POINTS__; do
  i=$((i+1))
  ( for p in $(echo $g | tr ',' ' '); do
      F=${p%%:*}; R=$(echo $p | cut -d: -f2); N=$(echo $p | cut -d: -f3); O=/work/out/w$i
      mkdir -p $O; gunzip -c /work/nets/net_${F}_r${R}_n${N}.v.gz > $O/net_${F}_r${R}_n${N}.v
      echo "POINT $p start $(date -u +%T)"; REUSE_NET=1 DSE_OUT=$O bash chip-design-engine/eval_traced.sh $F $R $N | sed "s/^/$p /"
    done ) > /work/out/w$i.log 2>&1 &
  PIDS="$PIDS $!"
done
wait $PIDS
kill $MON; publish
cp /work/pub/partial.tar.gz /work/pub/results.tar.gz
echo "exit=0 sha256=$(sha256sum /work/pub/results.tar.gz | cut -d' ' -f1) commit=$(git -C /work/repo rev-parse HEAD)" > /work/pub/DONE
