# EQ-1: formal equivalence of every Miner Core pipeline stage with a FIPS 180-4 reference

Date: 2026-12-01. Status: correctness result (no performance number). Evidence class: **A** for the proven statement below
(formal proof over all inputs); the wiring between stages stays **B** (simulation, golden model).
Reproduce (local only, not in CI per the compute rules; ≈ 3 min on 3 parallel jobs):
`bash formal/eq1/run_all.sh 3` → `proved 175 / 175`, three mutants caught. Tools: Yosys 0.33, ABC `iprove`.

## What is proven
`sha256d_miner` and `sha256d_miner_ab` are pipelines of one round module, `sha256_rounds_m #(R, START)`
(`sha256-virtual-asic/rtl/sha256d_miner.sv`). `formal/eq1/eq1_round.sv` compares that unchanged module with a
reference written from FIPS 180-4 (§4.1.2 functions, §6.2.2 round and message schedule). It does not reuse the RTL code.
All three outputs are compared for **every input value** (state 256 b, schedule window 512 b, the precomputed
`h + K[t] + W[t]` term 32 b; 800 free inputs, no assumptions):
- state after R rounds;
- the 16-word schedule window after R rounds (each round adds W[t+16] = σ1(W[t+14]) + W[t+9] + σ0(W[t+1]) + W[t]);
- the `h + K[t+R] + W[t+R]` term handed to the next stage.

Stages covered: every (R, START) that the miners instantiate for RPS = 1, 2, 3, 4. Hash 1 uses START = 3 + s·RPS and
hash 2 uses START = s·RPS, with R = min(RPS, 61 − s·RPS). That is **175 distinct stages, all proved** (`formal/eq1/results.txt`).

Mutation check: each of these must give a counterexample, and does (`OK … caught`):
- `MUT_SIG`: one schedule bit flipped in the comparison;
- `MUT_ROT`: Σ1 uses ROTR 7 instead of 6;
- `MUT_K`: wrong round constant.

The script accepts only ABC's `UNSATISFIABLE` for the "outputs differ" signal. An earlier draft checked the wrong
polarity, and the mutant exposed it; it was fixed before any result was recorded.

## What is not proven (still simulation only)
- The pipeline wiring: registers between stages, the hash-2 window initialisation (digest words + padding constants),
  nonce insertion, host-precomputed job words, and the AsicBoost lane sharing of the hash-1 window.
- The hash-1 → hash-2 feed-forward (midstate + state). The early-reject tail is covered separately by EXP-ER1.
- Gate-level netlists: the flow's LEC checks netlist against netlist only.

Together with EXP-ER1 this moves the round datapath, which is most of the logic, from simulation evidence to proof.
A full-pipeline proof would also need the wiring above. The next step is a bounded check of the stage-to-stage
connection (`aw[s+1] = w_out(s)`) on the RTL top with SymbiYosys, once sby is installed locally.
