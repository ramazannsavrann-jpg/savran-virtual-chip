# EXP-ER1: Formal proof of the early-reject rule (ADR-007)

Date: 2026-11-28. Status: correctness result (no performance number in this report).
Tools: Yosys 0.33, SymbiYosys (tag `yosys-0.33`), ABC PDR (proof, mutants), z3 (covers).
Reproduce (local only, not in GitHub CI per the compute rules): `bash formal/er1/run.sh` (about 35 s on 2 vCPU,
tool time, not a chip number).

## What was already in the RTL
The early reject is already implemented in `sha256d_miner` (v1), `sha256d_miner_ab` (AsicBoost) and
`sha256d_miner_jc`: hash 2 runs rounds 0..60 only and the candidate flag is
`found = (bst[NS][127:96] + 32'h5be0cd19 == 0)`, i.e. `e60 + IV7 == 0`
(sha256d_miner.sv:168, sha256d_miner_ab.sv:118, sha256d_miner_jc.sv:159). All three use `sha256_rounds_m` for
hash 2. Until now the safety of dropping rounds 61..63 was proven on paper (ADR-007) and checked in simulation;
the SymbiYosys property was deferred. `sha256d_miner_da` uses the same rule with its own round module
(`sha256_rounds_da`) and is NOT covered here (EXP-DA1 was rejected).

## What is proven (formal, for all inputs)
Wrapper `formal/er1/er1_tail.sv` has free (unconstrained) inputs: the 256-bit state after round 60, the
512-bit message window, the 32-bit h+K+W term and a 256-bit target. No `assume` is used; the target < 2^224
restriction is a precondition inside `valid_share`. It contains:
- an **independent FIPS 180-4 reference** for rounds 61..63 (`fips_round`, written from the standard), from
  which the full digest (state + SHA-256 IV) and the full Bitcoin compare
  `hash_int <= target`, `hash_int = int.from_bytes(digest[::-1], "big")`, are formed;
- the unchanged RTL module `sha256_rounds_m #(R=3, START=61)` from `rtl/sha256d_miner.sv`.

| Property | Statement | Result |
|---|---|---|
| TIE | RTL `sha256_rounds_m` (rounds 61..63) == FIPS reference, all 256 state bits | proven |
| L1 | RTL: h after round 63 == e after round 60 | proven |
| L2 | reference: H7 (64 rounds + feed-forward) == e60 + 0x5BE0CD19 | true by construction (Yosys folds it to a constant: h63 is e60 after three shifts); not a solver result |
| MAIN | `target < 2^224 && hash_int <= target  ->  !(e60 + IV7 != 0)` (valid share never rejected), digest from the FIPS reference | proven |
| cover 1 | a valid share is satisfiable over free inputs (MAIN is not vacuous) | reached |
| cover 2 | `!rejected && target < 2^224 && hash_int > target` satisfiable (filter is necessary, not sufficient) | reached |

The circuit is stateless, so the depth-1 proof is complete, not bounded. MAIN holds for every state after
round 60, hence for every header, nonce and target below 2^224.

## Mutation check (the proof is not vacuous)
`run.sh` re-runs the proof with deliberate bugs, each with ONLY the expected property enabled, and requires
`DONE (FAIL`. A PASS, an ERROR (e.g. a mutant that does not compile) or a timeout makes the script exit 1;
this was shown on a copy with a syntax error injected under MUT_IV (BAD line, exit 1).

| Mutant | Bug | Fails on |
|---|---|---|
| MUT_DROP4 | also drop round 60 (R=4 from START=60) | TIE, L1 |
| MUT_TARGET | allow target < 2^225 | MAIN |
| MUT_WORD | test f60 instead of e60 | MAIN |
| MUT_IV | add IV6 instead of IV7 | MAIN |
| MUT_NOFF | forget the feed-forward (test e60 == 0) | MAIN |
| MUT_K | reference uses K61 for round 62 | TIE |

## How the argument is composed (and what is not proven)
1. Formal (this report): for ANY state after round 60, testing `e60 + IV7 == 0` never rejects a valid share
   under real SHA-256 rounds 61..63 (MAIN), and the RTL round module agrees with those rounds (TIE).
2. Simulation (existing tests, golden model, re-run locally for this work): the miners' `bst[NS]` is the state
   after round 60. `run_miner_tests.py` RPS=1 and RPS=2, `run_miner_ab_tests.py --n 2 --rps 2` (2,022 lane
   outputs, 0 mismatches) and `run_miner_jc_tests.py`: all FUNCTIONAL [SIM], genesis nonce found.
3. By inspection: the miners' flag uses exactly the expression in the wrapper (`[127:96]` = e in the
   `{a..h}` packing, `+ 32'h5be0cd19`), and `found` and `h7_out` come from the same `h7` wire, so the
   simulated `h7_out` covers the `found` expression.

Limits, stated plainly:
- In the miners, `sha256_rounds_m` never executes rounds 61..63 of hash 2 (that is the point of the
  optimization). The link between the proof and the miner instances is step 3 (inspection of a copied
  expression), not a formal connection to the miner netlist.
- That the 61 computed rounds of each full pipeline equal SHA-256 for every nonce is general RTL correctness,
  covered by simulation only.
- The window convention used by the reference (hkw61 = h60+K61+W61, W62/W63 from the window) is that of the
  `sha256_rounds_m` ports. MAIN's digest does depend on W62/W63 (through H0..H6), but MAIN is proven for every
  W and every hkw61, so the convention cannot change its result; it matters only for TIE.
- Still open from ADR-007: nonce-precompute terms (W16, W17, w18, hkw3); `sha256d_miner_da` not covered.
- The hardware core remains specified for target < 2^224 only; easier targets use the software backend.

## Effect on performance
None new. Counted saving (analytic count, measured: no): a full double hash has 128 rounds; the miner skips
rounds 61..63 of hash 2, i.e. 3 of 128 (2.3%). (The pipeline instantiates 122 rounds: 61 of hash 1, since
rounds 0..2 are precomputed per job by the host, plus 61 of hash 2.) It has been in every
labelled miner number since EXP-0007; this work turns it from "proven on paper + simulated" into
"formally proven against FIPS 180-4 rounds".
