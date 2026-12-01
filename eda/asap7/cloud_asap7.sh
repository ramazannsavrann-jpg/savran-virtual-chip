#!/bin/bash
# Cloud-init user_data template for a one-shot asap7 PNR server (Hetzner). Filled in at creation time:
#   __REF__      branch holding the config (eda/asap7/__CONFIG__/config.mk)
#   __CONFIG__   config directory under eda/asap7/
#   __SWAP_GB__  swap file size (detailed route of large asap7 designs needs > 32 GB)
#   __TIMEOUT__  flow timeout in seconds (0 = no limit; founder rule 2026-12-01: no time limit)
# No credential of any kind is on the server: the repo is public, so it is cloned over HTTPS, and results are
# served read-only over HTTP (port 80, /pub only) for Claude to download and commit. Claude deletes the server via
# the API. The server never mines; it only runs OpenROAD-flow-scripts.
set -x
exec > /root/pnr_bootstrap.log 2>&1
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
RUN=/work/run___CONFIG___TC
D=/work/res/__CONFIG___TC
mkdir -p $D
progress() {
  NICK=$(ls $RUN/logs/asap7 2>/dev/null | head -1)
  { echo "start=$START"; echo "now=$(date -u +%FT%TZ)"; nproc; free -m; uptime;
    ls -la $RUN/logs/asap7/$NICK/base 2>/dev/null; echo; tail -25 /work/run.log; } > /work/pub/progress.tmp
  mv /work/pub/progress.tmp /work/pub/progress.txt
}
( while sleep 120; do progress; done ) &
MON=$!
# Peak memory of the flow: sample used RAM + used swap every 30 s.
( while sleep 30; do free -m | awk '/Mem:/{m=$3}/Swap:/{s=$3}END{print m+s}'; done > /work/mem.txt ) &
MEM=$!
docker run --rm -v /work:/work $IMG bash -c \
  "cd /OpenROAD-flow-scripts/flow && timeout __TIMEOUT__ make CORNER=TC DESIGN_CONFIG=/work/repo/eda/asap7/__CONFIG__/config.mk WORK_HOME=$RUN" \
  > /work/run.log 2>&1
RC=$?
kill $MON $MEM
progress
NICK=$(ls $RUN/logs/asap7 | head -1)
cp -r $RUN/reports/asap7/$NICK/base/* $D/ 2>/dev/null
cp $RUN/logs/asap7/$NICK/base/*.log $D/ 2>/dev/null
R=$RUN/results/asap7/$NICK/base
for f in 6_final.v 6_final.sdc; do [ -f $R/$f ] && gzip -c $R/$f > $D/$f.gz; done
tail -200 /work/run.log > $D/flow_tail.log
{ echo "start=$START"; echo "end=$(date -u +%FT%TZ)"; echo "exit=$RC"; echo "commit=$(git -C /work/repo rev-parse HEAD)"; nproc;
  echo "max_used_plus_swap_MB=$(sort -n /work/mem.txt | tail -1)"; free -m; } > $D/run_info.txt
find $D -size +40M -delete
tar -C /work/res -czf /work/pub/results.tar.gz __CONFIG___TC
echo "exit=$RC sha256=$(sha256sum /work/pub/results.tar.gz | cut -d" " -f1)" > /work/pub/DONE
