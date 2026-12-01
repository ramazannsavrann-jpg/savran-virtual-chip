# ARGE-M5: RPS=4 Miner Core at equal clock tightness, PNR + traced power

Date: 2026-12-01. Label: **PNR:sky130** (OpenROAD-flow-scripts, sky130hd, tt_025C_1v80, 1.80 V; extracted parasitics,
propagated clock tree). Contract: ADR-009. Status: audited, approved with fixes (`docs/audits/2026-12-01-ARGE-M5.md`). Follows ARGE-M3 (RPS=2, `2026-11-28-arge-m3-rps2-equal-tightness-pnr.md`)
and ARGE-M4 (RPS=3/4 traced power at SYNTH, `2026-11-28-arge-m4-rps34-traced-power.md`).

## Run
- Config `eda/pnr/miner_rps4_t18` (same RTL file and flow as EXP-0010 / ARGE-M3; top parameter `RPS 4`; SDC 18.0 ns;
  util 40 %, density 0.55). Pinned ORFS image `openroad/orfs@sha256:b7be8a1b…` (same as ARGE-M3).
- Hetzner ccx33 (8 dedicated vCPU, 32 GB + 16 GB swap), server 178410642, hel1. Flow 2026-11-30 22:28:42 → 2026-12-01
  02:35:56 UTC (4 h 07 min, exit 0); traced-power step on the same server until 03:14:19 UTC. RAM + swap peak 14,284 MiB (`free -m`).
  Template `eda/pnr/cloud_pnr_http.sh` (public repo cloned over HTTPS, no credential on the server, results fetched over HTTP).
  Server deleted after the results were committed (`hetzner.py delete` polled until the API no longer listed it).
  The template that ran is the one at commit ae94578; c464ffb later changed only the activity-log argument (see below).
  `run_info.txt` of this run does not record the cloned commit (branch `arge-m5` at ae94578/80ecdfa).
- Results: `eda/pnr/results/sha256d_miner_rps4_t18/` (`6_finish.rpt`, `6_report.log`, flow tail, run info, route summary);
  traced-power logs `eda/trace-power/logs/{gate_sim,sta_trace,activity}_pnr_t18_rps4.log`; final netlist/SPEF/SDC on branch
  `pnr-results-sha256d_miner_rps4_t18` (gzip, 78 MB SPEF).

## Clock tightness (ADR-009 ±5 %)
| | Target | WNS | Achieved period | Target ÷ achieved |
|---|---|---|---|---|
| RPS=1 (EXP-0010) | 5.0 ns | -1.79 ns | 6.79 ns | 0.736 |
| RPS=2 (ARGE-M3) | 9.0 ns | -3.55 ns | 12.55 ns | 0.717 |
| **RPS=4 (this run)** | 18.0 ns | -5.97 ns (`6_finish.rpt`, `period_min = 23.97`) | 23.97 ns | **0.751** |

Relative difference: +2.0 % vs RPS=1, +4.7 % vs RPS=2 → inside ±5 % for both (close to the edge against RPS=2).
RPS=4 has the highest ratio, i.e. it is the least over-constrained design; the residual difference favours RPS=4 slightly
(less timing repair, so slightly less area/power).

## Results (PNR:sky130)
| | RPS=1 (EXP-0010) | RPS=2 (ARGE-M3) | **RPS=4 (this run)** | RPS=4 vs RPS=2 |
|---|---|---|---|---|
| fmax | 147.4 MHz | 79.7 MHz | **41.71 MHz** | -48 % |
| Throughput (1 hash/cycle, SIM) | 147.4 MH/s | 79.7 MH/s | 41.7 MH/s | |
| Flip-flops | | 39,747 | 20,328 | -49 % |
| Cell area | 3.85 mm² | 2.80 mm² | **2.295 mm²** (55 % utilisation) | -18 % |
| Density (cell area) | 38.3 MH/s/mm² | 28.5 MH/s/mm² | **18.2 MH/s/mm²** | **-36 %** |
| Density (core area¹) | 20.3 MH/s/mm² | 15.3 MH/s/mm² | 9.95 MH/s/mm² (4.19 mm²) | -35 % |
| Flow power report (ORFS default activity) at target clock | 2.20 W @ 5 ns² | 0.896 W @ 9 ns | 0.339 W @ 18 ns² | |
| Energy per hash, flow report (ADR-009 Report A) | 11.0 nJ | 8.06 nJ | **6.10 nJ** | -24 % |
| **Traced** power (gate-level nonce scan, SPEF) at target clock | measured: no | 0.882 W | **0.332 W** | |
| **Traced energy per hash** (ADR-009 Report A) | measured: no | 7.94 nJ | **5.98 nJ** | **-25 %** |
| Traced split seq / comb / clock | | 34 / 44 / 22 % | 24 / 60 / 16 % | |
| Routing DRC (final detailed-route iteration) | | 0 | 0 | |
| Antenna violations left after repair | | 43 nets / 43 pins | 109 nets / 113 pins | |
| Max slew / max cap violations (finish) | 258 / 25 | 1,165 / 86 | 1,140 / 126 | |

¹ Core area = cell-type total incl. fill and tap cells (`6_report.log`), not a die/core report. RPS=2 is 79.69 / 5.215 = 15.3
(ARGE-M3 printed 15.4; rounding/area-source erratum, ratio unchanged).
² `[WARNING STA-2402] power activity propagation … did not converge after 50 passes` (`6_report.log:37`) for RPS=4, as for
RPS=1; RPS=2 t9 converged. So the flow-report row for RPS=4 is a non-converged estimate; the traced row does not depend on it.

Slew/cap violations mean part of the STA runs outside the library characterisation tables, which limits the accuracy
of both timing and power for all three designs (similar counts for RPS=2 and RPS=4).

Energy per hash = power at the target clock × target period (Report A). Leakage 1.0 µW, negligible, so Report B equals
Report A within rounding (derived, not run separately).

## Traced power on the placed design
- Gate-level nonce scan of the final PNR netlist (Icarus, 18 ns clock, `run_trace_power.py --period-ns 18.0`):
  **316/316 outputs correct, `found` flag errors 0, genesis nonce seen** → the placed-and-routed RPS=4 netlist is
  zero-delay gate-level FUNCTIONAL on this window (`gate_sim_pnr_t18_rps4.log`).
- OpenSTA with the flow SDC, propagated clock and extracted SPEF; VCD annotation 689,221 pins, 0 unannotated.
  As in ARGE-M3, the simulated netlist has no `ANTENNA_*` diode instances: STA-1648/1650 hit the 1000-message cap, and
  `6_report.log` lists 7,168 antenna diode cells (17,937 µm²), so their pin capacitance is missing from the traced figure
  (a small under-estimate; size not quantified, measured: no). Zero-delay simulation: glitch power is not included.
- **Traced 0.332 W vs flow report 0.339 W (-2.1 %)** — the same close match seen for RPS=2 (-1.6 %), here against a non-converged flow estimate (note ²). Vectorless rows in
  the same log: 0.1 → 0.150 W, 0.25 → 0.228 W, 0.5 → 0.358 W.
- Switching activity: mean **0.414 per 18 ns cycle** (derived: 0.115 × 18/5; raw log in 5 ns units). The log line (`activity_pnr_t18_rps4.log`, mean 0.115, "cycles=540")
  is in 5 ns units because the server script called `vcd_activity.py` without the period argument (default 5000 ps);
  0.115 × 18/5 = 0.414. The script is fixed (`cloud_pnr_http.sh` now passes the period). The power figures are unaffected: `trace_power.tcl`
  reads the SDC and VCD directly; `vcd_activity.py` is reporting only.

## What this means
- At equal tightness, going from RPS=2 to RPS=4 saves **25 % energy per hash (traced, PNR:sky130)** for **36 % less
  density** (cell area); flow-to-flow it is -24 %. RPS=1 → RPS=2 was -27 % energy (flow method) for -26 % density. The trade gets worse per step:
  energy gain stays about the same while the density loss grows.
- New best **sky130** energy in this project: **RPS=4, 5.98 nJ/hash traced (PNR:sky130)** (asap7 runs are a different node and
  not compared here), below the ADR-009 provisional energy
  target (< 7.5 nJ). The density target (> 45 MH/s/mm²) is **not met** (18.2, 60 % below). No single design meets both, so
  there is still **no "best in sky130" claim** (ADR-009 also needs a published open sky130 miner measured the same way).
- SYNTH vs PNR: ARGE-M4 predicted 2.73 nJ (SYNTH, 5 ns, no wires, no clock tree); PNR gives 5.98 nJ at 18 ns. PNR ÷ SYNTH
  is ×2.19 for RPS=4 and ×2.12 for RPS=2 (7.94 / 3.75), so the SYNTH ranking held and the ratio is nearly constant.
  This is an observation from two points, not a calibrated model.
- Same-node reference: ASICMiner 130 nm, **SILICON (published, derived)** ≈ 7.58 nJ/hash at 1.05 V (Taylor, IEEE Computer
  2017: 330 MH/s at 2.5 W; `docs/research/2026-11-28-same-process-baselines.md`). Not a valid
  comparison (different voltage, SILICON vs PNR, 1.80 V here); orientation only.
- Open questions (measured: no): glitch power (grows with logic depth, so it may hurt RPS=4 more than RPS=2); the 109
  remaining antenna violations (a fabrication-readiness issue: the design is not signoff-clean and not tape-out ready); RPS=4 at a voltage
  closer to silicon miners.

## Reproduce
```
# PNR + traced power in one server job (Hetzner ccx33, ~4 h 50 min):
python3 eda/cloud/hetzner.py create --name <n> --type ccx33 --template eda/pnr/cloud_pnr_http.sh \
  --set REF=<branch> --set CONFIG=miner_rps4_t18 --set SWAP_GB=16 --set TIMEOUT=0 --set TRACE=18.0
git fetch origin pnr-results-sha256d_miner_rps4_t18   # 6_final.{v,spef,sdc}.gz
```

Novelty: none claimed. RPS (several rounds per pipeline stage) is partial loop unrolling (e.g. Lien, Grembowski, Gaj,
CT-RSA 2004; Chaves et al., CHES 2006); this report measures its energy/density trade at PNR.
