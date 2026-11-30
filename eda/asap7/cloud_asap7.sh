#!/bin/bash
# Cloud-init user_data template for a one-shot asap7 PNR server (Hetzner). Filled in at creation time:
#   __DEPLOY_KEY__  repo-only write deploy key (created for this job, deleted from GitHub when the job ends)
#   __REF__         branch holding the config (eda/asap7/__CONFIG__/config.mk)
#   __CONFIG__      config directory under eda/asap7/
#   __RESULTS__     branch the server pushes results to
#   __SWAP_GB__     swap file size (detailed route of large asap7 designs needs > 32 GB)
#   __TIMEOUT__     flow timeout in seconds (keeps the server under the 4 h per-server limit)
# The server never mines; it only runs OpenROAD-flow-scripts and pushes reports. Claude deletes it via the API.
# Progress (stage logs, memory) is pushed every 15 min so the run can be watched without SSH.
set -x
exec > /root/pnr_bootstrap.log 2>&1
if [ __SWAP_GB__ -gt 0 ]; then
  fallocate -l __SWAP_GB__G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
fi
apt-get update -q && apt-get install -y -q docker.io git
mkdir -p /root/.ssh && chmod 700 /root/.ssh
cat > /root/.ssh/id_ed25519 <<'KEY'
__DEPLOY_KEY__
KEY
chmod 600 /root/.ssh/id_ed25519
ssh-keyscan github.com >> /root/.ssh/known_hosts
mkdir -p /work && cd /work
git clone --branch __REF__ git@github.com:ramazannsavrann-jpg/savran-virtual-chip.git repo
git clone --branch __REF__ git@github.com:ramazannsavrann-jpg/savran-virtual-chip.git out
cd /work/out && git config user.name "SAVRAN PNR server" && git config user.email "pnr@savran.local" && git checkout -b __RESULTS__
IMG=openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510
docker pull $IMG
START=$(date -u +%FT%TZ)
D=/work/out/eda/asap7/results/__CONFIG___TC
mkdir -p $D
RUN=/work/run___CONFIG___TC
snapshot() {  # $1 = commit message
  cd /work/out
  NICK=$(ls $RUN/logs/asap7 2>/dev/null | head -1)
  { echo "start=$START"; echo "now=$(date -u +%FT%TZ)"; nproc; free -m; uptime;
    ls -la $RUN/logs/asap7/$NICK/base 2>/dev/null; } > $D/progress.txt
  tail -40 /work/run.log > $D/flow_tail.log 2>/dev/null
  git add -A $D && git commit -q -m "$1" && git push -q origin __RESULTS__
}
( while sleep 900; do snapshot "asap7 __CONFIG__: progress"; done ) &
MON=$!
# Peak memory of the flow (cgroup-free: sample used+swap every 30 s).
( while sleep 30; do free -m | awk '/Mem:/{m=$3}/Swap:/{s=$3}END{print m+s}'; done > /work/mem.txt ) &
MEM=$!
docker run --rm -v /work:/work $IMG bash -c \
  "cd /OpenROAD-flow-scripts/flow && timeout __TIMEOUT__ make CORNER=TC DESIGN_CONFIG=/work/repo/eda/asap7/__CONFIG__/config.mk WORK_HOME=$RUN" \
  > /work/run.log 2>&1
RC=$?
kill $MON $MEM; sleep 5; rm -f /work/out/.git/index.lock
NICK=$(ls $RUN/logs/asap7 | head -1)
cp -r $RUN/reports/asap7/$NICK/base/* $D/ 2>/dev/null
cp $RUN/logs/asap7/$NICK/base/*.log $D/ 2>/dev/null
R=$RUN/results/asap7/$NICK/base
for f in 6_final.v 6_final.sdc; do [ -f $R/$f ] && gzip -c $R/$f > $D/$f.gz; done
tail -200 /work/run.log > $D/flow_tail.log
{ echo "start=$START"; echo "end=$(date -u +%FT%TZ)"; echo "exit=$RC"; nproc;
  echo "max_used_plus_swap_MB=$(sort -n /work/mem.txt | tail -1)"; free -m; } > $D/run_info.txt
rm -f $D/progress.txt
find $D -size +40M -delete
snapshot "asap7 __CONFIG__: final (exit $RC)"
