#!/usr/bin/env bash
# EXP-ER1: early-reject proof (ADR-007) + mutation checks. Local only (not in GitHub CI, compute rules).
# Proof: ABC PDR (complete; the circuit is stateless). Covers: z3. Mutants: ABC PDR with ONLY the expected
# property enabled (-DONLY_<tag>), so a FAIL names that property. Each mutant MUST end in "DONE (FAIL";
# PASS, ERROR (e.g. compile error) or timeout makes the script exit 1. Needs yosys >= 0.33, SymbiYosys (sby), z3.
set -u
cd "$(dirname "$0")"
rc=0
if timeout 600 sby -f er1.sby prove cover > er1.log 2>&1 && [ "$(grep -c 'DONE (PASS' er1.log)" = 2 ]; then
  echo "PASS  er1 prove+cover (TIE, L1, L2, MAIN proven; both covers reached)"
else echo "FAIL  er1 prove+cover (see er1.log)"; rc=1; fi
check() {  # mutant, expected failing property tag
  local m=$1 t=$2
  sed "s/^read -formal er1_tail.sv/read -formal -D$m -DONLY_$t er1_tail.sv/" er1.sby > mut_$m.sby
  timeout 600 sby -f mut_$m.sby mut > mut_$m.log 2>&1
  if grep -q "DONE (FAIL" mut_$m.log; then echo "OK    $m caught on $t"
  else echo "BAD   $m not caught on $t (see mut_$m.log)"; rc=1; fi
  rm -rf mut_${m}_mut mut_$m.sby
}
check MUT_DROP4  TIE
check MUT_DROP4  L1
check MUT_TARGET MAIN
check MUT_WORD   MAIN
check MUT_IV     MAIN
check MUT_NOFF   MAIN
check MUT_K      TIE
exit $rc
