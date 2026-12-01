# Next experiments (2026-12-01)

Follows `docs/audits/2026-12-01-technical-audit.md`. Costs: Hetzner ccx33 ≈ 0.22 €/h, cpx62 ≈ 0.21 €/h; account quota allows
one ccx33 + one cpx62 at a time. Every server job is asked to the founder first when it is new; jobs already queued in
HANDOFF section 7 run under the standing approval.

## Running now
| ID | What | Server | Expected output |
|---|---|---|---|
| ARGE-M6 | AsicBoost N=4 RPS=2, sky130 PNR at 9 ns + traced power | ccx33 | first sky130 PNR of AsicBoost; energy vs RPS=2 (7.94 nJ) |
| ARGE-M7 | AsicBoost N=4 RPS=4, sky130 PNR at 18 ns + traced power | cpx62 | does sharing add to RPS=4's 5.98 nJ? candidate new best |

## Queue (ordered by information per euro)
| # | ID | Hypothesis / question | Method | Cost | Class now |
|---|---|---|---|---|---|
| 1 | CI-AB | N4/RPS2 and N4/RPS4 stay FUNCTIONAL on every push | add two lines to `ci.yml` (~1 min CI) | 0 € | B (local runs pass) |
| 2 | DSE-1 | the engine can rediscover RPS × N Pareto points from SYNTH | `dse.py` → miner family, NSGA-II, SYNTH + traced SYNTH power on a cpx62 | ≈ 2–4 € | E |
| 3 | LATCH-1 | two-phase latch pipeline cuts sequential + clock power ≥ 30 % at equal function | slice RTL (8 rounds), SIM + SYNTH + PNR slice | ≈ 0.5 € | D (literature) |
| 4 | VDD-1 | a lower sky130 voltage corner cuts energy/hash ≈ V² at a measured fmax loss | re-time + re-power the M5/M7 netlist with the lower-voltage library (no new PNR) | ≈ 0.3 € | D |
| 5 | GLITCH-1 | RPS=4's gain survives glitch power | SDF-annotated gate simulation of M5 netlist, traced power | ≈ 0.5 € | E |
| 6 | MC-1 | multi-core overhead is small (< 5 %) | 2-core and 4-core PNR of RPS=4 with job broadcast + result OR | ≈ 3–6 € | E |
| 7 | EQ-1 | whole Miner Core equals the golden model | SymbiYosys/EQY bounded proof on a reduced-width or few-round instance | 0 € (local) | E |
| 8 | ANT-1 | antenna violations can be cleared without PPA change | ORFS antenna repair settings on RPS=4 | ≈ 1 € | E |

Rejected/parked with reasons: core-count sweep 1…2048 (see audit §4.1); naive SHA-256d core (dominated); MAP-Elites
(too few points); Jules (duplicates the coding agent).

## 30 / 60 / 90 days (realistic)
- **30 days**: M6, M7 reported and audited; CI-AB; DSE-1 on SYNTH with Pareto output; LATCH-1 and VDD-1 answered.
  Goal: one design that meets both ADR-009 targets on PNR:sky130 or a written reason why not.
- **60 days**: surrogate (SYNTH→PNR factor) fitted on ≥ 6 PNR points; MC-1; EQ-1 bounded proof; ANT-1 → first
  signoff-clean (DRC + antenna + timing) Miner Core at sky130.
- **90 days**: second workload pilot through the same pipeline (proposal: int8 matrix-multiply systolic tile — reuses the
  DSE/measurement method, has a real IP market); experiment report format and workload descriptor fixed in an ADR.
