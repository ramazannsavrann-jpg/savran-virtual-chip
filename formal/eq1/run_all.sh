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
RESF=$(mktemp)
xargs -P "$J" -L 1 timeout 1800 "$D/prove.sh" < $D/pairs.txt > $RESF 2>&1
{ echo "# EQ-1 results: commit $(git -C "$D" rev-parse --short HEAD) $(yosys -V | head -1) (yosys-abc iprove); $(date -u +%F)"
  sort -t= -k2,2n -k3,3n $RESF; } > $D/results.txt
P=$(grep -c "^PROVED" $RESF); N=$(wc -l < $D/pairs.txt); rm -f $RESF
echo "proved $P / $N"
rc=0; [ "$P" = "$N" ] || rc=1
mut() {  # name, R, START, expect (fail|pass), then: define | RTL-sed-expression
  local name=$1 r=$2 st=$3 want=$4 kind=$5 arg=$6 res
  if [ "$kind" = def ]; then timeout 1800 "$D/prove.sh" $r $st -D$arg > /dev/null; res=$?
  else local f; f=$(mktemp --suffix=.sv); sed "$arg" "$D/../../sha256-virtual-asic/rtl/sha256d_miner.sv" > $f
    cmp -s $f "$D/../../sha256-virtual-asic/rtl/sha256d_miner.sv" && { echo "BAD   mutant $name did not change the RTL"; rc=1; rm -f $f; return; }
    RTL=$f timeout 1800 "$D/prove.sh" $r $st > /dev/null; res=$?; rm -f $f; fi
  if { [ $want = fail ] && [ $res -ne 0 ]; } || { [ $want = pass ] && [ $res -eq 0 ]; }; then echo "OK    $name ($r,$st) expected $want"
  else echo "BAD   $name ($r,$st) expected $want"; rc=1; fi
}
# reference/comparison-side mutants
mut MUT_SIG 2 33 fail def MUT_SIG
mut MUT_ROT 2 33 fail def MUT_ROT
mut MUT_K   2 33 fail def MUT_K
# RTL-side mutants on a temporary copy of the RTL (repo RTL untouched)
mut RTL_SIGMA1_ROT 2 33 fail sed 's/rotr(nw\[63:32\], 19)/rotr(nw[63:32], 18)/'
mut RTL_K35_BIT    2 33 fail sed "s/35: k_const = 32'h53380d13/35: k_const = 32'h53380d12/"
# negative control: stage (1,32) reads only K33 (for its h+K+W output), not K35, so this mutant must still prove
mut RTL_K35_BIT_unused 1 32 pass sed "s/35: k_const = 32'h53380d13/35: k_const = 32'h53380d12/"
python3 "$D/anchor.py" && echo "OK    anchor: reference R=64 == hashlib (Icarus)" || { echo "BAD   anchor"; rc=1; }
exit $rc
