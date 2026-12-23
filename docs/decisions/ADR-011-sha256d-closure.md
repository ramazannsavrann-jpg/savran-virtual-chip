# ADR-011: SHA-256d is closed as validation workload 1 (Stage 0 gate report)

Status: accepted by the founder, 2026-12-23 ("256'yı kapat"). Closes Stage 0 of
`docs/plans/2026-12-01-master-roadmap.md` §4 eight days before the 2026-12-31 deadline, on existing evidence.
No new experiment, server or number is introduced here: every number below is copied from an already audited report,
with its label and source. Nothing is deleted: RTL, tests, formal proofs, configs, design memory and reports stay in the
repository and stay in CI.

## Decision
- SHA-256d work stops. No new SHA-256d RTL, PNR, sign-off repair or Hetzner run is started.
- The roadmap rule applies: "SHA-256d closes on 2026-12-31 in any case, with the open items written down". The open
  items are listed below; they are reopened only by a new founder decision.
- The SHA-256d data (design memory, PNR points, traced power) becomes the engine's first benchmark set: the engine
  work (Stage 1) must re-discover or beat these points on its own (roadmap §4 Stage 1 stop rule).
- Founder direction for the next stage (2026-12-23): the engine should generate new architectures itself and keep
  researching on its own; success is measured against the market, not against designs we found by hand.

## Stage 0 exit criteria (roadmap §4)
| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | ARGE-M6/M7 reported and audited | **Met** | `docs/benchmarks/2026-12-02-arge-m6-*.md`, `-arge-m7-*.md`; audits `docs/audits/2026-12-02-ARGE-M6.md`, `-ARGE-M7.md` |
| 2 | DSE-1 Pareto over RPS × N (× voltage), calibration reproduced | **Partly met** | Calibration reproduced (RPS=4 2.725 vs 2.73 nJ). Missing: N=2 energy points, several densities ("measured: no"), voltage not inside the engine. `docs/benchmarks/2026-12-02-dse1-util1-results.md`, audit 2026-12-16 |
| 3 | One final core signoff-clean at its declared clock | **Not met** | Best core (AsicBoost N=4 RPS=4): routing DRC 0, but 19 antenna nets, 2,341 slew / 239 cap violations, 18 ns target missed (achieved 25.29 ns) |
| 4 | Final core netlist gate-level FUNCTIONAL with traced energy | **Met** | 1,264 / 1,264 lane outputs match the golden model on the placed-and-routed netlist (zero-delay); traced 5.27 nJ/hash |
| 5 | One-command reproduction and a public report | **Partly met** | Each PNR has a one-line server command (`Reproduce` sections); no single script reproduces the whole series; this ADR is the summary report |

Gate rule outcome: two criteria partly met and one not met. Under the roadmap's own rule this is "Fix", but the
founder chose to close now; the misses are recorded as open items, not hidden.

## Final results (all FUNCTIONAL against `sha256-virtual-asic/golden/sha256_golden.py`)
| Design | Energy / hash | Density | Label | Source |
|---|---|---|---|---|
| Miner Core RPS=1 (baseline) | 11.0 nJ (flow power) | 38.3 MH/s/mm² | PNR:sky130 | EXP-0010 |
| Miner Core RPS=2 | 7.94 nJ (traced) | 28.5 MH/s/mm² (cell area) | PNR:sky130 | ARGE-M3 |
| Miner Core RPS=4 | 5.98 nJ (traced) | 18.2 MH/s/mm² (cell area) | PNR:sky130 | ARGE-M5 |
| AsicBoost N=4 RPS=2 | 6.84 nJ (traced) | 31.3 MH/s/mm² (cell area) | PNR:sky130 | ARGE-M6 |
| **AsicBoost N=4 RPS=4 (final core)** | **5.27 nJ (traced, tt_025C_1v80)** | 19.2 MH/s/mm² (cell area) | PNR:sky130 | ARGE-M7 |
| AsicBoost N=4 RPS=2 | 0.197 nJ (flow power) | 15.22 GH/s/mm² | PNR:asap7 (predictive 7 nm) | ASAP7-3 |
| AsicBoost N=4 RPS=6 (candidate, not placed) | 2.09 nJ (traced) | measured: no | SYNTH:sky130 | DSE-1 |

Energy per hash from baseline to final core: 11.0 → 5.27 nJ (PNR:sky130). The baseline number is flow power and the
final number is traced power, so the ratio is indicative, not an ADR-009 contract comparison.

Proven (class A): early reject loses no valid share for targets < 2^224 (EXP-ER1); all 175 Miner Core stages are
equivalent to a FIPS 180-4 reference (EQ-1). Real-network flow (class B, regtest only): 5 shares accepted and 5 blocks
added by Bitcoin Core (EXP-0003). Software backend: 15.96 MH/s on 2 vCPU with SHA-NI (EXP-0002, measured).

## What this workload did and did not show
- Every gain came from known, published techniques (partial unrolling / RPS, AsicBoost, early reject, midstate),
  applied by hand and measured; none is a new method. The novelty is only the open, measured PNR data.
- Rejected ideas are kept as data: round retiming (EXP-DA1, energy +7.6 %), CSA merging (EXP-0006), job-constant FFs
  (EXP-JC1/JC1b, gain inside noise).
- The DSE engine reproduced known points but did not find any point that was not designed by hand first.
- Competing with commercial Bitcoin miners stays class F (process and capital gap); vendor J/TH are at-the-wall
  system numbers and are not comparable with these core-only numbers.

## Open items (not done, reopened only by a founder decision)
1. Sign-off clean final core: antenna repair, slew/cap buffering, a clock the design meets (needs Hetzner).
2. AsicBoost N=4 RPS=6 PNR and the util 33 % measurement with a saved record (needs Hetzner).
3. DSE-1 missing points: N=2 energies, densities marked "measured: no".
4. Whole-pipeline formal equivalence RTL ↔ golden beyond stage equivalence; `sha256d_miner_da` not covered.
5. EXP-LAT1 latch pipeline (never started), JC1b formal equivalence (never started).
6. Glitch power (timed gate simulation) and multi-corner energy.
7. Real-network mining on testnet4 from the founder's PC (stage C of HANDOFF §2): not started.
