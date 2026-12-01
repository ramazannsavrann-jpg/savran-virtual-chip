# SAVRAN master roadmap: the discovery engine as the product, SHA-256d and ML-KEM as its validation workloads

Date: 2026-12-01, revision 1. The founder accepted the strategy and gave 8 corrections the same day; they are applied
here. Decision record: `docs/decisions/ADR-010-engine-first-pqc.md`.

## 0. Ground rules (founder, 2026-12-01)
- **Budget is zero.** No paid hardware, silicon, service or subscription is bought without the founder's explicit
  approval for that purchase. Hetzner compute stays under the existing standing approval and daily limit. Every stage
  below has a zero-budget path; a paid step is only an option offered to the founder.
- **The discovery engine is the core technology.** SHA-256d and ML-KEM are validation workloads that prove the engine;
  they are not the product by themselves.
- **No hopping between workloads.** After ML-KEM, the next workload is chosen only by the gate in §4. ML-KEM-768 first;
  512/1024 are evaluated after the 768 gate.
- **No result is claimed beyond its evidence.** No date in this plan is a guarantee. Commercial success is claimed only
  with measured comparison against real competitors and customer validation.

## 1. Answers in one place
| Question | Answer |
|---|---|
| Bitcoin mining chips | Not a product goal; competing is class F (3–5 nm process and capital gap). SHA-256d stays as the engine's first validation workload and closes by 2026-12-31. |
| Core technology | The SAVRAN discovery engine: it generates architectures, optimises them, verifies them and measures them (§3). |
| First commercial target workload | PQC, **ML-KEM-768** (FIPS 203). |
| Date A — technical prototype (not a guaranteed commercial delivery) | **Target 2027-09**: ML-KEM-768 IP prototype produced *by the engine*, verified, PNR-measured. FPGA measurement only if the founder approves a board. |
| Date A' — first paid licence | **Separate commercial milestone; no date promised.** It needs a legal entity, a customer and silicon or FPGA evidence; it is reviewed at each gate. |
| Date B — first silicon validated | **Target 2028-03, conditional on a founder-approved purchase** (shuttle slot). On the zero-budget path B does not happen; the plan continues on PNR/STA evidence and reports that limit. |
| Date C — competitive position | **Not dated as a guarantee.** It is declared only when the §5 conditions are measured (same-condition comparison with named competitors + customer validation). Earliest possible review point: 2029-06. |

## 2. Real capacity and gaps
Have:
- An open-PDK RTL → PNR flow (sky130, asap7) with traced gate-level power.
- Formal stage-equivalence tooling (EXP-ER1, EQ-1) and the independent audit loop.
- A first multi-objective DSE engine that reproduces known points (DSE-1 calibration: RPS=4 2.725 nJ vs 2.73 nJ in ARGE-M4).
- Library-corner conversion for voltage studies (VDD-1).
- Free local compute plus Hetzner under the standing approval.

Gaps (zero-budget workaround → paid option, founder decides):
| Gap | Zero-budget path | Paid option |
|---|---|---|
| FPGA measurement | FPGA synthesis/timing with open tools (Yosys + nextpnr) reported as SYNTH/PNR of an FPGA target, not "FPGA" | board ≈ 100–300 € |
| Silicon | PNR + calibrated STA only; state the gap | shuttle slot ≈ 0.5–10 k$ |
| Side-channel evidence | constant-time proof (information flow, formal) + simulated leakage (power traces from gate-level simulation, TVLA on simulated traces) | measurement kit ≈ 300–3,000 € |
| Commercial EDA sign-off | open-tool sign-off; RTL-level IP | partner / start-up programme |
| Licensing | open publication + technical reports | legal entity, licence template |
| Long detailed-route runs (10+ h for wiring-heavy designs) | engine predicts congestion before PNR; utilisation as a search knob | larger servers within the daily limit |

## 3. The engine: what "general" must mean (measured, not "runs on two workloads")
Engine capability metrics. Each one is measured at every gate:
| Capability | Metric | Gate target (Stage 1) | Gate target (Stage 2) |
|---|---|---|---|
| **Architecture generation** | share of candidates proposed by the engine (generators + mutation operators), not written by hand; number of distinct structural mutation types | ≥ 3 operators, ≥ 50 % of evaluated candidates engine-generated | ≥ 6 operators; ≥ 80 % engine-generated; ≥ 1 Pareto point that no human wrote |
| **Optimisation** | hypervolume of the found Pareto front vs exhaustive enumeration (where enumerable) or vs best hand design | ≥ 95 % of the exhaustive SHA front with ≤ 50 % of the evaluations | ML-KEM front dominates or equals the best hand-written ML-KEM variant on ≥ 2 objectives |
| **Verification** | share of accepted candidates with golden-model + KAT pass, formal stage equivalence where applicable | 100 % SIM-verified; formal on every reused datapath block | 100 %; KAT 100 %; constant-time check on all ML-KEM candidates |
| **Measurement** | surrogate error SYNTH → PNR (energy, area, fmax) on held-out PNR runs; every reported number labelled | ≤ 15 % median error on ≥ 6 PNR points | ≤ 10 % on ≥ 12 points |
| **Autonomy / cost** | evaluations per day without human action; cloud € per accepted Pareto point | ≥ 1 full cascade per day unattended | scheduler runs PNR jobs within quota and budget, deletes servers, files reports |

Building blocks:
1. Workload contract (descriptor, golden model, KAT source, throughput unit).
2. Parametric RTL generators with declared knobs.
3. Mutation operators recorded in the design memory.
4. Cascade with budgets (analytical → SIM → SYNTH → surrogate → selected PNR → traced power).
5. Calibrated surrogate.
6. NSGA-II / Bayesian search.
7. Automatic audit gates.
8. Cloud scheduler.

## 4. Stages, each ending in a continue / fix / stop decision
Decision rule at every gate:
- **Continue** if all exit criteria are met.
- **Fix** if at most two criteria are missed and a costed fix fits in ≤ 1 month at zero budget.
- **Stop or re-plan** if more are missed, or a "stop" criterion is hit.
The founder gets the gate report and the recommendation.

### Stage 0 — close SHA-256d as validation workload 1 (now → 2026-12-31)
Exit criteria:
1. ARGE-M6/M7 reported and audited.
2. DSE-1 Pareto over RPS × N (× voltage from VDD-1) with the calibration point reproduced.
3. One final core that is signoff-clean at its declared clock: setup and hold met, DRC 0, antenna 0, slew/cap 0.
4. The final core's netlist is gate-level FUNCTIONAL, with traced energy.
5. A one-command reproduction and a public report.

- Fix: if signoff-clean fails on slew/antenna, one repair iteration is allowed in January.
- Stop: no stop; SHA-256d closes on 2026-12-31 in any case, with the open items written down.

### Stage 1 — engine v2 (2027-01 → 2027-03)
Exit: the Stage-1 column of the §3 table. Keccak-f[1600] and an NTT unit are generated by the engine, FUNCTIONAL
against FIPS 202 / ML-KEM reference vectors, and formally checked per round or butterfly.
- Fix: one surrogate or generator rework month.
- Stop: if engine-generated candidates never beat hand designs on SHA-256d, re-plan the engine design
  (ADR) before starting ML-KEM.

### Stage 2 — ML-KEM-768 technical prototype (2027-04 → 2027-09) → date A (target, not guaranteed)
- Engine-generated ML-KEM-768 (KeyGen / Encaps / Decaps), constant-time by construction, bus wrapper.
- Comparison under the same conditions, all five axes together; one ratio alone is never the success criterion:
  area, energy per operation, latency, throughput, security (constant-time proof and simulated leakage).
  Competitors: published open and academic ML-KEM accelerators, re-synthesised in **our** flow on the same node and
  conditions where RTL is available; otherwise their published numbers, clearly labelled.

Exit:
- 100 % of the NIST KATs pass.
- Formal butterfly/NTT equivalence.
- Constant-time check passes.
- The Stage-2 column of the §3 table is met.
- The 5-axis table is complete.
- No open audit finding.

Rules:
- Fix: if any axis is worse than the best same-condition competitor by > 2×, one optimisation round.
- Stop: if all five axes are dominated, the engine has not proven value on this workload. Re-plan; do not switch to a
  new workload to hide it.
- After the gate: evaluate ML-KEM-512/1024 support (expected to be mostly parameter changes) and ML-DSA as the second
  PQC algorithm, by the same gate rule.

### Stage 3 — external evidence (from 2027-10; paid steps only with founder approval)
- **Zero-budget path:** publish the reproducible reports and invite external reviewers.
- **Approved-budget path:** FPGA board, then a shuttle test chip containing the ML-KEM-768 core and the SHA-256d final core.
  Shuttle exit criteria:
  - KAT pass on silicon;
  - measured energy and fmax within ±25 % of our PNR prediction, error reported either way → date B.

### Stage 4 — commercial (no promised date)
Two separate milestones:
- **A' — first paid licence (commercial milestone):** needs a legal entity, a customer evaluation and FPGA or silicon
  evidence.
- **C — competitive position:** declared only when **all** of the following hold:
  - same-condition measured comparison with named commercial or academic competitors on area, energy, latency,
    throughput and security;
  - side-channel evidence acceptable to a customer;
  - at least one customer validation (evaluation report or licence).

Until then the wording is "technical prototype", never "competitive product".

## 5. Order of work from now (serves the engine first)
1. December: Stage-0 criteria — ARGE-M6/M7, DSE-1 full space, VDD-1 audit fixes, final core sign-off.
2. December, in parallel at zero cost: engine capability metrics instrumented, so Stage 0 already reports the §3
   numbers (generation share, hypervolume vs exhaustive, surrogate error).
3. January: workload contract + generator interface; Keccak as the first engine-generated block.
