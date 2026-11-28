# ASAP7-1 (part 2) — SAVRAN Miner Core RPS=2 on asap7 7 nm (post-global-route)

Date: 2026-11-28. Work item `ASAP7-1`. Branch `asap7-miner`. Slices: `docs/benchmarks/2026-11-28-asap7-slices.md`.

Label: **PNR:asap7, stopped after global route** (placement, CTS, global route and post-GRT timing repair done;
**detailed routing not completed** — the 8 GB session machine ran out of memory, peak 7.75 GB, in the first detailed-route
iteration). Timing and power use global-route parasitic estimates, not extracted detailed-route parasitics.

## Setup
- RTL: `sha256-virtual-asic/rtl/sha256d_miner.sv`, `RPS=2` — the same file and parameter as EXP-0012 (FUNCTIONAL, CI).
- Flow: ORFS Docker `openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510`, platform asap7,
  **TC corner** (TT libraries, 0.70 V, 25 °C), default switching activity.
- Run 1 (util 40 %, density 0.55, 800 ps): failed in global route with congestion (GRT-0116); post-CTS period 2071 ps.
  Summary in `eda/asap7/results/miner_rps2_TC/run1_failed/`.
- Run 2 (this result): `CORE_UTILIZATION 25`, `PLACE_DENSITY 0.45`, clock target 2000 ps (≈ the achieved period, so timing
  repair does not inflate area — this also answers the clock-tightness note in the slice audit). Config: `eda/asap7/miner_rps2/`.
  Reports: `eda/asap7/results/miner_rps2_TC/`.

## Results

Both nodes are compared **at the same flow stage (global route)**. sky130 values come from
`eda/pnr/results/sha256d_miner_rps2/5_global_route.rpt` (EXP-0012); its final-route values are given for reference.

| Metric | sky130 tt, EXP-0012 at GRT (PNR:sky130) | sky130 final route | asap7 TC at GRT (PNR:asap7) | asap7 / sky130 at GRT |
|---|---|---|---|---|
| Clock target / achieved period | 10.0 / 11.74 ns | 10.0 / 12.16 ns | 2000 / 2013 ps | |
| fmax | 85.18 MHz | 82.2 MHz | **496.7 MHz** | ×5.83 |
| Flip-flops | 39,747 | 39,747 | 39,747 | same |
| Standard-cell (design) area | 2.774 mm² (from 6_report.log, final route) | 2.774 mm² | **0.0354 mm²** (35,409 µm²) | ÷78 |
| Hashes/s per mm² cell area | 30.7 M | 29.6 M | **14.0 G** | ×457 |
| Total power at target clock | 0.787 W @ 10 ns | 0.803 W @ 10 ns | 0.112 W @ 2 ns | |
| Power split FF / comb / clock | 34.5 / 42.9 / 22.6 % | 34.7 / 43.4 / 21.9 % | 36.9 / 41.6 / 21.5 % | similar |
| Energy per hash (power × target period) | 7.87 nJ | 8.03 nJ | **0.224 nJ** | ÷35.1 |
| ≈ J/TH (this flow only, core logic) | ≈ 7,870 | ≈ 8,030 | **≈ 224** | |

On sky130 the step from global route to final route cost fmax −3.5 % and power +2 %; a similar shift is expected on asap7
once detailed routing is done (to measure).
Throughput: one nonce per clock (II = 1, SIM) × 496.7 MHz (PNR:asap7, post-GRT) ≈ 497 MH/s per core.
Energy method identical to EXP-0012. Leakage 43 µW (0.04 %).

## What this does and does not say
- For the same RTL, the asap7 TC estimate is about ×457 density and ÷35 energy per hash versus sky130 tt, both at global
  route — consistent with the slice study (×455–497, ÷35). This is **not a pure node effect**: the runs also differ in
  utilisation/density (25 % / 0.45 vs 40 % / 0.55), clock tightness (99 % vs 85 % of the achieved period at global route), voltage
  (0.70 V vs 1.8 V), library calibration (predictive vs silicon), and image tag (pinned digest vs `orfs:latest`, same image ID
  per the slice audit). Treat the ratios as order-of-magnitude.
- The power split barely changes, so flip-flops + clock (≈ 58 %) remain the main lever at 7 nm.
- ≈ 224 J/TH is **not comparable with vendor J/TH figures** (vendor numbers are at-the-wall system figures on different
  processes and operating points; here: core logic only, predictive library at 0.70 V, default activity, no detailed route).
  The asap7 libraries are characterised only at 0.70–0.77 V, so supply-voltage scaling cannot be evaluated in this flow.

## Next
1. Finish detailed routing on a ≥ 16 GB machine (Hetzner, same config) → full PNR:asap7.
2. Run RPS=1 and AsicBoost N-lane on asap7 with the same settings, to test the slice-study hypothesis
   (FF/work-reducing ideas keep their value at 7 nm; path-shortening ideas do not).
3. Traced activity (ARGE-M2) on the asap7 netlist.
