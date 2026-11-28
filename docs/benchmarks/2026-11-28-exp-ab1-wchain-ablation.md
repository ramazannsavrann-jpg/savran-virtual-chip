# EXP-AB1 step 1 — ablation: how much of the Miner Core is the hash-1 W chain?

Label: **SYNTH:sky130** (Yosys + ABC, sky130_fd_sc_hd tt_025C_1v80, `-D 5000`, cell area only, no wires).
Script: `python3 sha256-virtual-asic/synth/run_synth_sky130.py --design {miner|ha_wchain} --unroll 2,1 --target-ps 5000`.
Date: 2026-11-28. Machine: 2 vCPU workspace (~15 min for all four runs).

## Why
AsicBoost (arXiv:1604.00575; overt form = BIP 310 version rolling) gives N midstates (different header versions)
the same block-2 message words. Hash 1's message schedule (the W chain) then runs once and feeds N state lanes.
Hash 2 cannot be shared. The share of area that the hash-1 W chain takes is the ceiling of the saving.

## What was measured
- `rtl/ablation/ha_wchain.sv`: the hash-1 W chain of `rtl/sha256d_miner.sv` alone, same input stage, same per-stage
  512-bit window registers, same update arithmetic. It outputs the 60 words W4..W63 that the state path reads
  (the bus a shared chain would broadcast). Round 63's look-ahead word W64 is not output because the miner never uses it.
- Correctness: **FUNCTIONAL** against `golden.message_schedule()`: `tests/run_wchain_tests.py --rps 1..4`,
  20 random header tails × 60 words, 1,200/1,200 match for each RPS; plus a streaming test (new nonce every clock,
  stage s checked against the nonce applied s clocks earlier): 7,230 / 8,130 / 8,430 / 8,580 words match at RPS 1/2/3/4.
  Both in CI.
- Full miner synthesised in the same run with the same script and `-D`.

## Results (SYNTH:sky130)

| | Miner Core area | fmax est. | W chain area | W chain delay | **W chain share** |
|---|---|---|---|---|---|
| RPS=1 | 2.789 mm² (231,828 cells) | 200.7 MHz | 0.616 mm² (42,132 cells) | 3.65 ns | **22.1%** |
| RPS=2 | 2.029 mm² (201,649 cells) | 121.6 MHz | 0.377 mm² (30,232 cells) | 3.65 ns | **18.6%** |

Raw values above are copied from `runs/synth_sky130_{miner,ha_wchain}.json` (gitignored). Those JSONs show
`ff_cells: 0` because the flip-flop parser did not match this yosys `stat` format; the parser is fixed for future
runs, the area is unaffected (RPS=1 matches the power baseline's 2.789 mm²).
For RPS ≤ 15 every word the state path reads is a register output, so the cut between the W chain and the rest is
at registers and the two areas should add up closely.

The W chain's logic delay (3.65 ns) is shorter than the miner's critical path (4.98 ns at RPS=1, 8.22 ns at RPS=2),
so sharing it should not lower fmax. A broadcast to N lanes adds fanout buffers; that cost is not in this number.

## What AsicBoost could give — ablation estimate (SYNTH:sky130, derived: calculated from the two measured areas, not measured)
Per-lane area with N lanes = (miner − W chain) + W chain / N; same fmax assumed.

| N lanes | RPS=1 gain in hash/s/mm² | RPS=2 gain |
|---|---|---|
| 2 | +12.4% | +10.2% |
| 4 | **+19.9%** | **+16.2%** |
| 8 | +24.0% | +19.4% |

Plan acceptance (HANDOFF item 1): N=4 must give ≥ +10%. **The ablation estimate clears it at both RPS**
(margin 9.9 pp at RPS=1, 6.2 pp at RPS=2). This is necessary, not sufficient: the real N-lane RTL decides.
Comparison with the literature: the 18.75% figure (analytical, Hanke) is a work saving s(1−1/N) with s = 25%;
as a throughput gain it is +23.1%. Our area savings at N=4 are 16.6% (RPS=1) and 13.9% (RPS=2), both below it.

## Limits
- Estimate, not a strict bound. It assumes the areas add up (cut at registers, see above). Things that lower the gain
  and are not counted: broadcast wiring (a 1,920-bit word bus to N lanes, cell area excludes wires), fanout buffers,
  N sets of per-job inputs (midstate, st3) and N hk precompute paths (per lane, already in "the rest").
  Things that raise it: the nonce counter and fill logic can also be shared. Hash 2 is never shared (in "the rest").
- Area only. The W chain's share of power is not measured (needs the power flow).
- SYNTH numbers are ~2× optimistic on power and ~33% on fmax versus PNR (EXP-0010); the ratio may move after layout.
- Needs a pool/host that does version rolling (BIP 310 mask); without N colliding midstates there is nothing to share.
- No novelty claimed: AsicBoost is published prior art.

## Next
EXP-AB1 step 2: `sha256d_miner_ab #(N, RPS)` with one shared hash-1 W chain, N state lanes, N hash-2 pipelines;
golden-model test for all lanes; synthesis at N=1 (must equal the miner) and N=2/4.
