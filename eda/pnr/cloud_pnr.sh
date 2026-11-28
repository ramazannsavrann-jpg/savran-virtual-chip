#!/bin/bash
# Cloud-init user_data template for a one-shot PNR server (Hetzner). __DEPLOY_KEY__ is filled in at creation time.
# The server: installs Docker, clones the private repo with a repo-only deploy key, runs OpenROAD-flow-scripts for the
# SAVRAN Miner Core (config __CONFIG__, nickname __NICK__), pushes reports to branch pnr-results, then idles (Claude deletes the server via the API).
set -x
exec > /root/pnr_bootstrap.log 2>&1
apt-get update -q && apt-get install -y -q docker.io git
mkdir -p /root/.ssh && chmod 700 /root/.ssh
cat > /root/.ssh/id_ed25519 <<'KEY'
__DEPLOY_KEY__
KEY
chmod 600 /root/.ssh/id_ed25519
ssh-keyscan github.com >> /root/.ssh/known_hosts
mkdir -p /work && cd /work
git clone git@github.com:ramazannsavrann-jpg/savran-virtual-chip.git repo
IMG=openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510
docker pull $IMG
START=$(date -u +%FT%TZ)
docker run --rm -v /work:/work $IMG bash -c \
  "cd /OpenROAD-flow-scripts/flow && timeout 21600 make DESIGN_CONFIG=/work/repo/eda/pnr/__CONFIG__/config.mk WORK_HOME=/work/run_miner" \
  > /work/run_miner.log 2>&1
RC=$?
cd /work/repo && git config user.name "SAVRAN PNR server" && git config user.email "pnr@savran.local"
git checkout -b pnr-results-__NICK__
mkdir -p eda/pnr/results/__NICK__
cp -r /work/run_miner/reports/sky130hd/__NICK__/base/* eda/pnr/results/__NICK__/ 2>/dev/null
cp /work/run_miner/logs/sky130hd/__NICK__/base/6_report.log eda/pnr/results/__NICK__/ 2>/dev/null
# ARGE-M3: keep the final netlist and parasitics for traced (VCD) power on the placed design.
R=/work/run_miner/results/sky130hd/__NICK__/base
for f in 6_final.v 6_final.spef 6_final.sdc; do [ -f $R/$f ] && gzip -c $R/$f > eda/pnr/results/__NICK__/$f.gz; done
tail -200 /work/run_miner.log > eda/pnr/results/__NICK__/flow_tail.log
{ echo "start=$START"; echo "end=$(date -u +%FT%TZ)"; echo "exit=$RC"; nproc; free -g | head -2; } > eda/pnr/results/__NICK__/run_info.txt
git add -A eda/pnr/results/__NICK__ && git commit -m "PNR results: __NICK__ (exit $RC)" && git push -f origin pnr-results-__NICK__
