# ASAP7-1 (part 2) — SAVRAN Miner Core RPS=2 on asap7 7 nm (full route + global-route comparison)

Date: 2026-11-28. Work items `ASAP7-1` (global route) and `ASAP7-1b` (full route). Slices: `docs/benchmarks/2026-11-28-asap7-slices.md`.

Label: **PNR:asap7**. The first section is the full flow (detailed route finished, 0 DRC, 0 antenna violations).
The later sections compare both nodes at global route, as first written (the 8 GB session machine ran out of memory in
detailed routing, peak 7.75 GB; `eda/asap7/results/miner_rps2_TC/5_2_route_tail_OOM.log`).

## Full route (ASAP7-1b, PNR:asap7, TC)
- Run: Hetzner cpx62 hel1 (16 vCPU, 31 GB), 2026-11-28 15:23–16:10 UTC (47 min flow, exit 0); server 178086209 deleted
  after download. Same config, same pinned image, inputs sent via cloud-init (repo files only), results returned encrypted.
- Determinism check: this run's `5_global_route.rpt` is byte-identical to the session run's (`eda/asap7/results/miner_rps2_TC/`).
- Detailed route peak memory **≈19.7 GiB** (GNU time `Peak memory: 20606152KB` = KiB; router's own peak 20,123 MB), 16 min 32 s on
  16 vCPU — a 16 GB machine would most likely not have been enough.
- A parallel attempt on GitHub Actions (ASAP7-2, run 46149312097, branch `asap7-route`) also died in detailed routing
  (artifact `status.txt`: exit 2; route log: make error 247 at peak 7.46 M KiB) although the run's job conclusion is
  `success` (GitHub API, run 46149312097); it produced no full-route result.
- Reports: `eda/asap7/results/miner_rps2_TC_full/` (`6_finish.rpt`, `6_report.log`, DRC, antenna, route log tail, run info).

| Metric | sky130 tt final (PNR:sky130, EXP-0012) | asap7 TC global route | **asap7 TC final (PNR:asap7)** | asap7 final / sky130 final |
|---|---|---|---|---|
| Clock target / achieved period | 10.0 / 12.16 ns | 2000 / 2013 ps | 2000 / **2004.2 ps** (WNS −4.19 ps) | |
| fmax | 82.2 MHz | 496.7 MHz | **498.96 MHz** | ×6.07 |
| Standard-cell (design) area | 2.774 mm² | 0.0354 mm² | **0.0354 mm²** (35,409 µm²) | ÷78.3 |
| Hashes/s per mm² cell area | 29.6 M | 14.0 G | **14.1 G** | ×476 |
| Total power at target clock | 0.803 W @ 10 ns | 0.112 W @ 2 ns | **0.110 W** @ 2 ns | |
| Power split FF / comb / clock | 34.7 / 43.4 / 21.9 % | 36.9 / 41.6 / 21.5 % | 37.4 / 41.7 / 20.9 % | similar |
| Energy per hash (power × target period) | 8.03 nJ | 0.224 nJ | **0.220 nJ** | ÷36.5 |
| ≈ J/TH (this flow only, core logic) | ≈ 8,030 | ≈ 224 | **≈ 220** | |
| Routing DRC / antenna | see EXP-0012 | — | **0 / 0** (see note) | |

DRC/antenna evidence: the final detailed-route iteration reports `DRT-0199 Number of violations = 0` (47,212 → 3,316 → 1,374 → 21 → 0;
`5_2_route_drc_iterations.log`) and ANT-0001/0002 = 0 (`5_2_route_tail.log`); `5_route_drc.rpt` and `drt_antennas.log` are empty files.

On asap7 the global-route → final step changed fmax +0.5 % and power −1.8 % (on sky130 it was −3.5 % / +2 %), so the
global-route comparison below holds. Throughput: II = 1 (SIM) × 498.96 MHz (PNR:asap7) ≈ 499 MH/s per core.
The confounders listed below (utilisation, clock tightness — now 99.8 % vs 82 % —, voltage, library calibration) apply
equally to the final-route ratios.

## Setup (all asap7 runs)
- RTL: `sha256-virtual-asic/rtl/sha256d_miner.sv`, `RPS=2` — the same file and parameter as EXP-0012 (FUNCTIONAL, CI).
- Flow: ORFS Docker `openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510`, platform asap7,
  **TC corner** (TT libraries, 0.70 V, 25 °C), default switching activity.
- Run 1 (util 40 %, density 0.55, 800 ps): failed in global route with congestion (GRT-0116); post-CTS period 2071 ps.
  Summary in `eda/asap7/results/miner_rps2_TC/run1_failed/`.
- Run 2 (this result): `CORE_UTILIZATION 25`, `PLACE_DENSITY 0.45`, clock target 2000 ps (≈ the achieved period, so timing
  repair does not inflate area — this also answers the clock-tightness note in the slice audit). Config: `eda/asap7/miner_rps2/`.
  Reports: `eda/asap7/results/miner_rps2_TC/`.

## Results at global route (both nodes)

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

On sky130 the step from global route to final route cost fmax −3.5 % and power +2 %; on asap7 it was +0.5 % fmax / −1.8 % power
(measured in ASAP7-1b, full-route section above).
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
  processes and operating points; here: core logic only, predictive library at 0.70 V, default activity, no detailed route in this section).
  The asap7 libraries are characterised only at 0.70–0.77 V, so supply-voltage scaling cannot be evaluated in this flow.

## Next
1. ~~Finish detailed routing~~ done (ASAP7-1b, above). Detailed route peaked at ≈19.7 GiB, so (inference) plan for ≥ 24 GB RAM: use Hetzner cpx62, not GitHub Actions.
2. Run RPS=1 and AsicBoost N-lane on asap7 with the same settings, to test the slice-study hypothesis
   (FF/work-reducing ideas keep their value at 7 nm; path-shortening ideas do not).
3. Traced activity (ARGE-M2) on the asap7 netlist.
