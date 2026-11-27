# EXP-0007: SAVRAN Miner Core v1 (`sha256-virtual-asic/rtl/sha256d_miner.sv`)

Fully pipelined SHA-256d nonce search, one nonce per clock (latency 125). Built on the pc round (EXP-0005).
Per-job host precompute: midstate, state after rounds 0..2 of block 2, W2, W16, W17. Hash 1 = rounds 3..63;
hash 2 = rounds 0..60 only (H7 = e60 + IV7, ADR-007); padding words and IV are literals (folded); no init
state carried per stage. `found` = H7 == 0 candidate; host does the full 256-bit compare.

FUNCTIONAL [SIM]: 5 random jobs, 1,375 consecutive outputs, 0 H7 mismatches vs golden; genesis block: `found`
exactly at nonce 2083236893 (`tests/run_miner_tests.py`, CI).

| Metric | Value | Label |
| --- | --- | --- |
| Area (one netlist, incl. flip-flops) | 3,638,873 um2 | SYNTH:sky130 |
| Period (ABC logic delay 4,081 ps + 450 ps flip-flop allowance) | 4,531 ps -> 220.7 MHz | SYNTH:sky130 |
| SHA-256d hashes/s per core | 220.7 M | SYNTH:sky130 |
| SHA-256d hashes/s per mm2 | **60.7 M** | SYNTH:sky130 |
| Reference: 2 x pipe_pc S64 compressions (88.7 M comp/s/mm2 / 2) | 44.4 M hashes/s/mm2 | SYNTH:sky130 |
| Gain from miner-specific structure | +37% | SYNTH:sky130 (same flow, D=3000) |

Not silicon. 130 nm open PDK, no placement/routing. Commercial miners use 3-5 nm; no comparison is claimed.
Pending: independent-auditor review, OpenROAD PNR.
