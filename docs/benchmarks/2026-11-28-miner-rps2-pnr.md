# EXP-0012 — Miner Core at RPS=2: place-and-route vs RPS=1 (sky130hd)

Label: **PNR:sky130** (OpenROAD-flow-scripts Docker `openroad/orfs:latest`, sky130hd, tt corner, default switching activity).
Design: `rtl/sha256d_miner.sv` with `RPS=2` (ORFS `VERILOG_TOP_PARAMS`), **FUNCTIONAL** (`run_miner_tests.py --rps 2`, CI).
Run: Hetzner CPX62 hel1, 2026-11-27 21:53–23:21 UTC (1 h 28 min), exit 0. Server 177997429 deleted 23:40 UTC.
Raw reports: `eda/pnr/results/sha256d_miner_rps2/`. Config: `eda/pnr/miner_rps2/`. Plan + acceptance: `docs/plans/EXP-0012-rps2-pnr-plan.md`.
Baseline: EXP-0010 (`docs/benchmarks/2026-11-27-miner-core-v1-pnr.md`), same flow, same utilisation/density.

## Results

| Metric | RPS=1 (EXP-0010) | RPS=2 (EXP-0012) | Change |
|---|---|---|---|
| Clock target / WNS | 5.0 ns / -1.79 ns | 10.0 ns / -2.16 ns | |
| fmax (target − WNS) | 147.4 MHz (6.79 ns) | **82.2 MHz** (12.16 ns) | -44% |
| Flip-flops | 78,595 | **39,747** | -49% |
| Clock buffers + inverters | 14,383 | 7,872 | -45% |
| Standard-cell area | 3.848 mm² | **2.774 mm²** | -28% |
| Hashes/s per mm² cell area | 38.3 M | **29.6 M** | **-23%** |
| Total power (at target clock) | 2.20 W @ 5 ns | 0.803 W @ 10 ns | |
| Power split FF / comb / clock | 42.8 / 28.9 / 28.3 % | 34.7 / 43.4 / 21.9 % | FF+clock 71% → 57% |
| Energy per hash (power × target period) | 11.0 nJ | **8.03 nJ** | **-27%** |
| ≈ J/TH (this flow only) | ≈ 11,000 | **≈ 8,030** | |

One nonce per clock in both (II=1, SIM). Energy per hash uses power × the SDC period, as in EXP-0010
(dynamic energy per cycle is roughly period-independent; leakage is ~1 µW and negligible).
Deviation from the plan: the plan said power × *achieved* period. Power was computed at the target clock, so the
target period is the consistent choice. Plan-literal figures: 2.20 W × 6.79 ns = 14.9 nJ, 0.803 W × 12.16 ns = 9.76 nJ,
ratio 0.65. Both methods pass.

## Acceptance (from the plan)
Ratio RPS=2 / RPS=1 energy per hash = 8.03 / 11.0 = **0.73 ≤ 0.75 → ACCEPTED (provisional)** (plan-literal method: 0.65).
Provisional because the clock targets were not equally tight: RPS=1 at 74% of its fmax period (5/6.79), RPS=2 at 82%
(10/12.16). A tighter target costs more timing-repair buffers and clock power, which favours RPS=2, and the margin is thin.
Also different: I/O delays 0.5 ns (RPS=1) vs 1.0 ns (RPS=2). Final acceptance needs a rerun at equal tightness
(RPS=2 at ~9.0 ns, or RPS=1 at ~6.8 ns) with ratio ≤ 0.75.
If confirmed, RPS=2 becomes the "low J/TH" line; RPS=1 stays the "max density" line.

## Synthesis vs layout
| | SYNTH:sky130 (EXP-0011) | PNR:sky130 |
|---|---|---|
| Energy per hash vs RPS=1 | -40% | -27% |
| Density vs RPS=1 | -17% | -23% |
| RPS=2 fmax | 121.6 MHz | 82.2 MHz (-32%, same gap as RPS=1: -33%) |

The saving shrinks after layout because combinational logic (two rounds per stage, 47,364 timing-repair buffers)
is now the largest power group (43%), and RPS=2 missed timing by more (WNS -2.16 ns vs -1.79 ns).

## DRC
Both runs leave an empty final `5_route_drc.rpt`. The iteration-5 snapshot `5_route_drc.rpt-5.rpt` lists
31 metal-spacing entries for RPS=1 (the number EXP-0010 reported) and 17 for RPS=2. Whether the final route is clean
needs a check of the detailed-route log (to verify). Antenna check: RPS=2 52 pin / 47 net violations (RPS=1: 3 / 3).
Not sign-off clean.

## Limits
- Default switching activity, not a simulation trace; power at the target clock, not at fmax. Default activity leaves out
  glitching, which grows with two rounds per stage. RPS=1's log has an activity-propagation non-convergence warning
  (STA-2402); RPS=2's does not.
- Not comparable to vendor J/TH (different process, voltage, at-the-wall). Comparison only inside this flow.
- Audited: `docs/audits/2026-11-28-EXP-0012.md` (changes applied; acceptance provisional).

## Next
- Equal-tightness rerun (RPS=2 at ~9.0 ns) to make the acceptance final.
- Clock gating / fewer timing-repair buffers: retry at a 12.5 ns target (closer to fmax) to see if buffer count and
  combinational power drop.
- Stack with the FF levers from the literature list (AsicBoost W-sharing, latch pipeline).
