# ASAP7-1 — same round slices on a 7 nm predictive node (PNR:asap7)

Date: 2026-11-28. Work item `ASAP7-1` in `docs/KAYIT.md`. Branch `asap7-flow`.

## Why
sky130 (130 nm) is the only free, open, manufacturable PDK in our flow, so it stays the **real baseline**.
Commercial Bitcoin ASICs are made at 5 nm and below, so sky130 numbers cannot be compared with them directly.
ASAP7 is a free academic 7 nm **predictive** PDK (Arizona State / ARM). It cannot be manufactured, but it lets us
check (a) which of our architecture gains survive at a modern node and (b) roughly how far a modern node moves the numbers.

## Setup
- RTL: exactly the EXP-0008 slices (`eda/pnr/slices.sv`, 4 one-round pipeline stages, serial in / XOR-folded out),
  `slice_pc` = `sha256_rounds_pc`, `slice_base` = `sha256_rounds`. No RTL change.
- Flow: OpenROAD-flow-scripts Docker `openroad/orfs:latest` (pulled 2026-11-28; Yosys 0.68+post), platform `asap7`,
  `CORE_UTILIZATION 40`, `PLACE_DENSITY 0.6`, clock target 400 ps (deliberately unreachable so the flow reports the
  minimum period). Configs: `eda/asap7/slice_*`. Script: `eda/asap7/run.sh`. Reports: `eda/asap7/results/`.
- Corners: **TC** = asap7 TT libraries, 0.70 V, 0 °C (used for all comparisons with sky130 tt_025C_1v80);
  BC = ORFS default FF libraries, 0.77 V, 25 °C (shown for reference only).
- Power: ORFS `report_power`, default activity, at the 400 ps SDC clock; energy per cycle = power × 0.4 ns
  (same method as `docs/benchmarks/2026-11-27-pnr-slices.md`).
- Routing DRC: 0 violations in all four runs.

## Results (PNR:asap7)

| Slice | Corner | Min period | fmax | Design area | Power @400 ps | Energy / cycle |
|---|---|---|---|---|---|---|
| pc | TC | 916.2 ps | 1091.4 MHz | 1,734 µm² | 21.3 mW | 8.52 pJ |
| base | TC | 1009.2 ps | 990.9 MHz | 1,598 µm² | 19.7 mW | 7.88 pJ |
| pc | BC | 650.2 ps | 1537.9 MHz | 1,688 µm² | 27.5 mW | 11.0 pJ |
| base | BC | 708.3 ps | 1411.8 MHz | 1,576 µm² | 25.7 mW | 10.3 pJ |

## Same slice, sky130 tt (PNR:sky130, EXP-0008) vs asap7 TC (PNR:asap7)

| Slice | fmax | Area | Energy / cycle | Throughput per area (1 result/cycle) |
|---|---|---|---|---|
| pc | 173.3 → 1091.4 MHz (×6.3) | 125,268 → 1,734 µm² (÷72) | 295 → 8.5 pJ (÷35) | ×455 |
| base | 142.9 → 990.9 MHz (×6.9) | 114,526 → 1,598 µm² (÷72) | 272 → 7.9 pJ (÷35) | ×497 |

Different PDKs, different voltages (1.8 V vs 0.70 V), predictive vs silicon-calibrated libraries: treat the ratios as
an order-of-magnitude estimate of what a modern node gives, not as a measured chip.

## Findings
1. **The pc (h+K+W precompute) gain mostly disappears at 7 nm.** pc vs base throughput per area:
   +10.8 % on sky130 (PNR:sky130) but only **+1.5 % (TC) / +1.7 % (BC)** on asap7 (PNR:asap7).
   fmax gain shrinks from +21 % to +10 %; pc still costs ~8 % more area and ~8 % more energy per cycle.
   For energy per hash (what mining needs) base is better at 7 nm (7.88 vs 8.52 pJ, −7.5 %).
   Conclusion: architecture choices that only shorten the logic path must be re-checked at a modern node;
   choices that remove flip-flops or work (RPS, AsicBoost N-lane, early reject) are the ones to prioritise.
2. A modern node is worth roughly ×450–500 throughput per area and ÷35 energy per round for the same RTL
   (PNR:asap7 vs PNR:sky130). This is why sky130 numbers are 2–3 orders of magnitude away from commercial miners,
   and why that gap says nothing about our architecture by itself.
3. Flow works end-to-end on asap7 with 0 DRC; full Miner Core runs next (`eda/asap7/miner_rps2`).

## Not measured
Real switching activity (ARGE-M2 work), multiple seeds, voltage scaling, silicon. measured: no for anything above PNR.
