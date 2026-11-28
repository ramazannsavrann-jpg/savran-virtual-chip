# EXP-AB1 step 2 — AsicBoost Miner Core (N lanes share one hash-1 W chain)

Correctness: **FUNCTIONAL** (SIM). Area/timing: **SYNTH:sky130** (Yosys + ABC, sky130_fd_sc_hd tt_025C_1v80, `-D 5000`,
cell area only, no wires, same script and `-D` as the step-1 ablation).
RTL: `sha256-virtual-asic/rtl/sha256d_miner_ab.sv` (#(N, RPS); compile with `rtl/sha256d_miner.sv`).
Test: `sha256-virtual-asic/tests/run_miner_ab_tests.py --n N --rps R`.
Synth (raw JSONs are gitignored; exact commands):
```
python3 sha256-virtual-asic/synth/run_synth_sky130.py --design miner_ab --unroll 1 --set RPS=2 --tag _rps2_n1 --target-ps 5000
python3 sha256-virtual-asic/synth/run_synth_sky130.py --design miner_ab --unroll 2 --set RPS=2 --tag _rps2_n2 --target-ps 5000
python3 sha256-virtual-asic/synth/run_synth_sky130.py --design miner_ab --unroll 4 --set RPS=2 --tag _rps2_n4 --target-ps 5000
python3 sha256-virtual-asic/synth/run_synth_sky130.py --design miner_ab --unroll 1 --set RPS=1 --tag _rps1_n1 --target-ps 5000
python3 sha256-virtual-asic/synth/run_synth_sky130.py --design miner_ab --unroll 4 --set RPS=1 --tag _rps1_n4 --target-ps 5000
```
Date 2026-11-28, 2 vCPU workspace (N=4 runs needed swap; ~45–80 min each). Prior art: AsicBoost (arXiv:1604.00575), BIP 310.

## Design
- Shared: nonce counter, fill counter, hash-1 W input stage and W window registers (`wc[s]`).
- Per lane l (one header version): st3/hk input, hash-1 state chain, digest add with its own midstate, hash 2, H7.
- Each lane instantiates the unchanged `sha256_rounds_m` with `.w_in(aw[s])` (shared) and `w_out` unconnected,
  so the lane's own W update is removed by synthesis; equivalence to the miner per lane is by construction and tested.
- Outputs: one nonce per clock, `h7_out[N]`, `found[N]` (candidate, ADR-007 rule unchanged).

## Correctness (SIM)
| N, RPS | Random jobs (3 jobs, lanes = random versions) | Genesis | II=1 + wrap |
|---|---|---|---|
| 1, 1 | 831 lane-outputs, 0 mismatches | found only at 2083236893 | yes |
| 4, 1 | 3,324, 0 mismatches | only lane 1 (real version), also start = winning nonce | yes |
| 2, 2 | 2,022, 0 mismatches | only lane 1 | yes |
| 4, 2 | 4,044, 0 mismatches | only lane 1 | yes |
CI runs N=4/RPS=1 and N=2/RPS=2.

## Results (SYNTH:sky130)

| RPS | N | Area | Area per hash | vs N=1 (same run) | fmax est. | Hashes/s per mm² |
|---|---|---|---|---|---|---|
| 2 | 1 | 2.035 mm² | 2.035 mm² | — | 125.7 MHz | 61.8 M |
| 2 | 2 | 3.685 mm² | 1.842 mm² | **-9.5% area/hash** | 124.5 MHz | 67.6 M |
| 2 | 4 | 6.992 mm² | 1.748 mm² | **-14.1% area/hash** | 125.2 MHz | 71.6 M |
| 1 | 1 | 2.791 mm² | 2.791 mm² | — | measured: no | — |
| 1 | 4 | 9.288 mm² | 2.322 mm² | **-16.8% area/hash** | measured: no | — |

- N=1 equals the plain miner: 2.035 vs 2.029 mm² (RPS=2), 2.7905 vs 2.7894 mm² (RPS=1).
- Density gain at equal fmax (area only): RPS=2 N=2 **+10.5%**, N=4 **+16.4%**; RPS=1 N=4 **+20.2%**.
  With the ABC fmax estimates, RPS=2 N=4 is +16.0% (71.64 vs 61.76 M/mm²); fmax did not drop (125.2 vs 125.7 MHz).
  The ABC estimate is noisy by ~3%: the plain RPS=2 miner gives 121.6 MHz against 125.7 MHz for the nearly identical N=1 netlist.
- Step-1 ablation estimate vs measured area per hash: RPS=2 N=2 1.840 vs 1.842, N=4 1.746 vs 1.748;
  RPS=1 N=4 2.327 vs 2.322 mm². The estimate held within 0.3%.
- RPS=1 fmax: the ABC timing step returned no delay for the N=1 and N=4 runs (the plain miner run gave 200.7 MHz).
  Cause not recorded (the script did not log ABC's return code; swap/memory likely). fmax measured: no.
  RPS=1 density is stated at equal fmax only.

## Acceptance (HANDOFF item 1: N=4 ≥ +10% hash/s/mm²)
**Met at synthesis level**: main evidence RPS=2: +16.4% (area at equal fmax), +16.0% with ABC fmax estimates.
RPS=1: +20.2% (derived, assumes equal fmax).

## Limits
- SYNTH only. Wires are not in cell area: the shared W window fans out to N lanes, so routing and fanout buffers
  will eat part of the gain; PNR is needed (EXP-0010 showed synthesis optimistic by ~2× on power, 33% on fmax).
- Power not measured. Per-hash energy should also drop (shared W registers and logic switch once for N hashes),
  but that needs the power flow.
- Requires version rolling from the pool/host (BIP 310 mask) and N midstates per job from the host.
- Not novel: AsicBoost is published; this is an implementation and measurement in our flow.

## Next
- PNR:sky130 of RPS=2 N=4 (or a 2-lane slice to keep runtime low) on the cloud server, with power.
- Stack with RPS=2 (already used here) and the latch / clock-gating levers.
