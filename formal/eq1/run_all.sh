#!/usr/bin/env bash
# EQ-1: every (R, START) stage that sha256d_miner / sha256d_miner_ab instantiate for RPS = 1..4 (hash 1: START = 3 + s*RPS,
# hash 2: START = s*RPS, R = min(RPS, 61 - s*RPS)), plus mutants that must fail. Local only. Usage: formal/eq1/run_all.sh [jobs]
set -u
D=$(cd "$(dirname "$0")" && pwd)
J=${1:-3}
python3 - > $D/pairs.txt <<'PY'
pairs = set()
for rps in (1, 2, 3, 4):
    ns = (61 + rps - 1) // rps
    for s in range(ns):
        r = min(rps, 61 - s * rps)
        pairs.add((r, 3 + s * rps)); pairs.add((r, s * rps))
for r, st in sorted(pairs): print(r, st)
PY
echo "$(wc -l < $D/pairs.txt) stages"
xargs -P "$J" -L 1 timeout 1800 "$D/prove.sh" < $D/pairs.txt > $D/results.txt 2>&1
P=$(grep -c "^PROVED" $D/results.txt); N=$(wc -l < $D/pairs.txt)
echo "proved $P / $N"
rc=0; [ "$P" = "$N" ] || rc=1
for m in MUT_SIG MUT_ROT MUT_K; do
  if timeout 1800 "$D/prove.sh" 2 33 -D$m > /dev/null; then echo "BAD   mutant $m was not caught"; rc=1; else echo "OK    mutant $m caught"; fi
done
exit $rc
