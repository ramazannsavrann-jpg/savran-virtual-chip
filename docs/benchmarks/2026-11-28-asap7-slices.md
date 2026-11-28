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
- Flow: OpenROAD-flow-scripts Docker `openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510`
  (pulled 2026-11-28 as `:latest`; Yosys 0.68+post; same image ID as the sky130 runs), platform `asap7`,
  `CORE_UTILIZATION 40`, `PLACE_DENSITY 0.6`, clock target 400 ps (deliberately unreachable so the flow reports the
  minimum period). Configs: `eda/asap7/slice_*`. Script: `eda/asap7/run.sh`. Reports: `eda/asap7/results/`.
- Corners (from the .lib headers): **TC** = asap7 TT libraries, 0.70 V, 25 °C (`PVT_0P7V_25C`; used for all comparisons
  with sky130 tt_025C_1v80); BC = ORFS default FF libraries, 0.77 V, 0 °C (`PVT_0P77V_0C`; reference only).
  Note: ORFS `platforms/asap7/config.mk` has the two temperature variables swapped (TC=0C, BC=25C); the libs are authoritative.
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

sky130 values (fmax, design area, power) are taken from `docs/benchmarks/2026-11-27-pnr-slices.md` (EXP-0008); the
committed sky130 `6_finish.rpt` files hold fmax and power but not the design-area line.

**Clock-target disclosure:** the targets are not equally tight. asap7 used 400 ps against a 916–1009 ps achieved period
(≈0.42×); sky130 used 4.5 ns against 5.77–7.0 ns (≈0.7×). Timing repair (upsizing/buffering) therefore worked harder
on asap7, which can bias area, power and the pc-vs-base comparison by a few percent. Not rerun yet at near-fmax targets.

| Slice | fmax | Area | Energy / cycle (4-stage slice) | Throughput per area (1 result/cycle) |
|---|---|---|---|---|
| pc | 173.3 → 1091.4 MHz (×6.3) | 125,268 → 1,734 µm² (÷72) | 295 → 8.5 pJ (÷35) | ×455 |
| base | 142.9 → 990.9 MHz (×6.9) | 114,526 → 1,598 µm² (÷72) | 272 → 7.9 pJ (÷35) | ×497 |

Different PDKs, different voltages (1.8 V vs 0.70 V), predictive vs silicon-calibrated libraries: treat the ratios as
an order-of-magnitude estimate of what a modern node gives, not as a measured chip.

## Findings
1. **The pc (h+K+W precompute) gain is not distinguishable from zero at 7 nm.** pc vs base throughput per area:
   +10.8 % on sky130 (PNR:sky130) vs +1.5 % (TC) / +1.7 % (BC) on asap7 (PNR:asap7). One seed, one run each, and
   unequal clock pressure (see disclosure) — a ~1.5 % difference is within normal place-and-route noise, so this is
   "no measurable gain", not a measured small gain. The fmax advantage shrinks from +21 % to about +10 %.
   pc costs about 8 % more energy per cycle (8.52 vs 7.88 pJ, default activity) — the same direction as sky130 (+8.6 %), so not new.
   **Hypothesis (one data point, not yet tested):** ideas that only shorten the logic path lose value at modern nodes;
   ideas that remove flip-flops or work (RPS, AsicBoost N-lane, early reject) should be prioritised and re-checked on asap7.
2. For the same RTL, asap7 TC vs sky130 tt gives roughly ×6–7 fmax, ÷72 area, ÷35 energy per cycle of the 4-stage slice,
   and ×450–500 throughput per area (PNR:asap7 vs PNR:sky130; different PDKs, voltages and library calibration —
   an order-of-magnitude estimate only). Process node alone moves the numbers by this much, so sky130 results must not
   be compared with commercial chips made at modern nodes.
3. Flow works end-to-end on asap7 with 0 routing DRC; full Miner Core runs next (`eda/asap7/miner_rps2`).

## Not measured
Real switching activity (ARGE-M2 work), multiple seeds, voltage scaling, silicon. measured: no for anything above PNR.
