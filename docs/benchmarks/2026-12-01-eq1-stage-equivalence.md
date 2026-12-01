# EQ-1: formal equivalence of every round stage of the Miner Core family (RPS 1–4) with a FIPS 180-4 reference

Date: 2026-12-01. Status: correctness result (no performance number); audited (`docs/audits/2026-12-01-EQ-1.md`).
Evidence class: **A relative to the trusted tools** (Yosys 0.33 front end + ABC `iprove`; formal proof over all inputs)
for the stage statement below. The wiring between stages stays **B** in this project's convention: FUNCTIONAL
against the golden model in RTL simulation, CI.
Reproduce (local only, not in CI per the compute rules; ≈ 3–5 min tool time on 3 parallel jobs, not a chip number):
`bash formal/eq1/run_all.sh 3` → `proved 175 / 175`, six mutants as expected, anchor OK (`formal/eq1/results.txt`).

## What is proven
`sha256d_miner` and `sha256d_miner_ab` are pipelines of one round module, `sha256_rounds_m #(R, START)`
(`sha256-virtual-asic/rtl/sha256d_miner.sv`). `formal/eq1/eq1_round.sv` compares that unchanged module with a
reference written from FIPS 180-4 (§4.1.2 functions, §6.2.2 round and message schedule). It does not reuse the RTL code.
All three outputs are compared for **every input value** (state 256 b, schedule window 512 b, the precomputed
`h + K[t] + W[t]` term 32 b; 800 free inputs, no assumptions):
- state after R rounds;
- the 16-word schedule window after R rounds (each round adds W[t+16] = σ1(W[t+14]) + W[t+9] + σ0(W[t+1]) + W[t]);
- the `h + K[t+R] + W[t+R]` term handed to the next stage.

Stages covered: every (R, START) that `sha256d_miner`, `sha256d_miner_ab` and `sha256d_miner_jc` instantiate for
RPS = 1, 2, 3, 4 (the auditor elaborated all three in Yosys and found the same 175 pairs). Not covered: RPS ≥ 5 (not used
in the repo) and `sha256d_miner_da` (own round module `sha256_rounds_da`). Hash 1 uses START = 3 + s·RPS and
hash 2 uses START = s·RPS, with R = min(RPS, 61 − s·RPS). That is **175 distinct stages, all proved** (`formal/eq1/results.txt`).

Mutation check (`run_all.sh`), each with the expected result:
- reference/comparison side, must fail: `MUT_SIG` (one schedule bit flipped), `MUT_ROT` (Σ1 ROTR 7 instead of 6),
  `MUT_K` (wrong round constant);
- RTL side on a temporary copy of the RTL, must fail: σ1 rotate 19 → 18, one bit of K35 flipped (2,33);
- negative control, must still prove: the same K35 mutant at stage (1,32), which does not read K35.
The auditor additionally caught 7 RTL mutants of their own (wrong W slot, Maj→Ch, `hkw` from h instead of g,
truncated carry, K34 and K35 bits).

Independence of the reference (audit F1): the reference was written from the standard, but its expressions look like the
RTL's and both pass through the same Yosys front end. So it is also checked against known answers in a different
simulator: `formal/eq1/anchor.py` runs `eq1_round #(R=64, START=0)` in Icarus on 5 messages. In every case reference +
IV equals `hashlib` SHA-256 (e.g. `""` → e3b0c442…, `"abc"` → ba7816bf…) and the RTL comparison gives `bad = 0`.
`prove.sh` also checks the AIG shape (800 inputs, 0 latches, 1 output, > 0 AND gates) so a constant or folded miter
cannot pass.

The script accepts only ABC's `UNSATISFIABLE` for the "outputs differ" signal. An earlier draft checked the wrong
polarity, and the mutant exposed it; it was fixed before any result was recorded.

## What is not proven (still simulation only)
- The pipeline wiring: registers between stages, the hash-1 input stage (`a_hk0`, `w18`, padding constants), the hash-2
  window initialisation (digest words + padding constants), nonce insertion, host-precomputed job words, the AsicBoost
  lane sharing of the hash-1 window and per-lane `mid`/`st3` slicing, and the `sha256d_miner_jc` register changes.
- The output stage: H7 addition, `found`, `out_valid` / `nonce_out`, the fill counter.
- The hash-1 → hash-2 feed-forward (midstate + state). The early-reject tail is covered separately by EXP-ER1.
- Gate-level netlists: the flow's LEC checks netlist against netlist only.

Together with EXP-ER1 this moves the round datapath (all round and schedule logic of both hashes) from simulation
evidence to proof; its share of the cell area is not measured separately here.
A full-pipeline proof would also need the wiring above. The next step is a bounded check of the stage-to-stage
connection (`aw[s+1] = w_out(s)`) on the RTL top with SymbiYosys, once sby is installed locally.
