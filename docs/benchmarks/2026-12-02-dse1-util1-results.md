# DSE-1 and UTIL-1: first engine sweep over the Miner Core family, and the AsicBoost routability limit

Date: 2026-12-02. Status: **audited 2026-12-16, approved with fixes** (`docs/audits/2026-12-16-DSE-1-UTIL-1.md`).
Engine: `chip-design-engine/dse_miner.py` + `eval_traced.sh` (cascade SIM → SYNTH → gate-level nonce scan → traced
OpenSTA power, 5 ns clock, ADR-009 Report A). Label: **SYNTH:sky130** (Yosys + ABC `-D 5000`, no wires, no clock tree,
tt_025C_1v80); energy = traced power × 5 ns ÷ hashes per clock. Raw data: `chip-design-engine/design_memory.jsonl` (plain miner points;
the AsicBoost N=4 traced powers are only in `results/dse1_trace_only/w*.log` and `sta_ab_r*_n4.log`, RESULT_TRACED:
3.49 / 2.10 / 1.67 W for RPS 1 / 3 / 6, × 5 ns ÷ 4 hashes per clock),
`chip-design-engine/results/dse1_util1_server/`, `chip-design-engine/results/dse1_trace_only/`.

## DSE-1 results (SYNTH:sky130, traced; every point FUNCTIONAL in RTL and at gate level against the golden model)
| Design | Energy / hash | Density (ABC fmax est.) | Note |
|---|---|---|---|
| Miner RPS=1 | 5.40 nJ | 72.0 MH/s/mm² | reproduces ARGE-M2 (5.40) — calibration |
| Miner RPS=2 | 3.75 nJ | 60.0 | reproduces ARGE-M2 (3.75) — calibration |
| Miner RPS=3 | 3.07 nJ | 48.5 | reproduces ARGE-M4 (3.07) — calibration |
| Miner RPS=4 | 2.725 nJ | 37.4 | reproduces ARGE-M4 (2.73) — calibration |
| Miner RPS=6 | 2.38 nJ | 27.6 | new |
| Miner RPS=8 | 2.195 nJ | 21.5 | new |
| AsicBoost N=4 RPS=1 | 4.36 nJ (−19 % vs RPS=1) | measured: no (ABC timing gave no delay for RPS=1, known issue) | new; gate 904/904 |
| AsicBoost N=4 RPS=3 | 2.63 nJ (−14 %) | 56.1 (+16 %) | new; gate 1224/1224 |
| AsicBoost N=4 RPS=6 | **2.09 nJ (−12 %)** | measured: no (first server stopped before it) | new; gate 1304/1304 |

- The AsicBoost energy gain shrinks with RPS: −19 % at RPS=1, −14 % at 3, −12 % at 6. The PNR points fit the trend:
  −13.8 % at RPS=2 (ARGE-M6) and −11.7 % at RPS=4 (ARGE-M7, indicative). The shared hash-1 W chain is a smaller share of
  the design as RPS grows.
- AsicBoost N=4 RPS=6, at 2.09 nJ, is below plain RPS=8 at 2.195 nJ. At SYNTH level, sharing beats further stage merging.
  This is a candidate for the next PNR; it is not a PNR result.
- Not measured (Hetzner paused): N=2 points except density; AsicBoost RPS=8; densities marked "measured: no".
- Engine failures found and fixed during the run:
  - the first parser read a fixed 12-line window after the power table header (RPS=1 lost; corrected record appended);
  - the cloud image had no C++ compiler, so Verilator failed (template fixed; the engine now stores the test output);
  - the VCD path for AsicBoost points was prefixed twice, so power was missing (fixed).
  The first DSE server's FAILED_FUNCTIONAL records are environment failures, not design failures; see their
  `failure_output_tail`.

## UTIL-1: global-route overflow vs core utilisation, AsicBoost N=4 RPS=2 (sky130hd, 9 ns, density = util + 0.15)
| Util | Routing resource usage | Wire overflow | Via overflow | Detailed route |
|---|---|---|---|---|
| 30 % | 37.4 % | 4.3 | 0.25 | converged to 0 (ARGE-M6 run 2) |
| 33 % ² | 40.7 % | 2.9 | 0.18 | not run |
| 36 % | 44.4 % | **2,896** | **203** | not run |
| 40 % | (run 1, map not saved) | — | — | had not converged after 10 iterations (stopped) |

Utilisation values are the configured targets (`CORE_UTILIZATION`). The placer reported 29.7 % for the 28 % run and
38.2 % for the 36 % run (`GPL-0019`), so measured placement utilisation is about 2 points above the label.

² The 33 % row has **no saved record** in the repo (no `util/u33` log); it was read on the server before the server was
deleted. Treat it as unverified (class D). With saved records, 30 % routes cleanly (overflow 4.3, ARGE-M6 run 2,
`eda/pnr/results/sha256d_miner_ab_n4_t9_u30/5_1_grt.log`) and 36 % overflows (2,896, `util/u36/5_1_grt.log`). So the
routability limit lies between 30 % and 36 %; 33 % is the likely edge but no saved record shows it. Pick ≤ 30 % for
AsicBoost N=4 on sky130hd until a 33 % `make grt` is rerun and saved. The 28 % run is
partial (stopped with the server). The engine should run `make grt` and reject points with overflow above ≈ 10
before committing to detailed route; this is the first congestion filter, and its threshold is calibrated on 2 saved points (30 % and 36 %).

## Cost
- DSE/UTIL server 178609579 ≈ 4 h (≈ 0.9 €); first DSE server (no compiler) ≈ 0.05 €.
- Trace-only server 178640431 ≈ 3 h (≈ 0.7 €).
- All deleted and verified via the API.
