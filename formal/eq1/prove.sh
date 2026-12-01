#!/usr/bin/env bash
# EQ-1: prove sha256_rounds_m #(R, START) == FIPS reference for all inputs (combinational miter, ABC iprove).
# Usage: formal/eq1/prove.sh <R> <START> [define]   -> prints PROVED / FAILED. Needs yosys + yosys-abc (local only).
# env RTL=<file> proves against another copy of sha256d_miner.sv (used for RTL-side mutants in run_all.sh).
set -u
R=$1; S=$2; DEF=${3:-}
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/../.." && pwd)
T=$(mktemp -d)
yosys -q -p "read_verilog -sv $DEF ${RTL:-$ROOT/sha256-virtual-asic/rtl/sha256d_miner.sv} $D/eq1_round.sv; \
  hierarchy -top eq1_round -chparam R $R -chparam START $S; proc; flatten; opt -fast; \
  techmap; opt -fast; aigmap; write_aiger -zinit -map $T/m.map $T/m.aig" > $T/y.log 2>&1 || { echo "ERROR yosys R=$R START=$S"; cat $T/y.log | tail -5; exit 2; }
# Shape check: 800 free inputs, no latches, exactly one output (bad), a non-empty AND graph.
read -r _ _ NI NL NO NA < <(head -c 64 $T/m.aig | head -1)
if [ "$NI" != 800 ] || [ "$NL" != 0 ] || [ "$NO" != 1 ] || [ "$NA" -le 0 ]; then
  echo "ERROR AIG shape I=$NI L=$NL O=$NO A=$NA R=$R START=$S"; rm -rf $T; exit 2; fi
# The single AIG output is bad; iprove answers UNSATISFIABLE only if bad can never be 1 (SAT gives a counterexample).
OUT=$(yosys-abc -c "read_aiger $T/m.aig; strash; iprove" 2>&1 | grep -E "SATISFIABLE|UNDECIDED|rror" | tail -1)
rm -rf $T
echo "$OUT" | grep -q "^UNSATISFIABLE" && { echo "PROVED R=$R START=$S"; exit 0; }
echo "FAILED/UNKNOWN R=$R START=$S: $OUT"; exit 1
