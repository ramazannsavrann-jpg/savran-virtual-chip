# SAVRAN master roadmap: from the SHA-256d experiment to a commercially competitive IP business

Date: 2026-12-01. Status: **proposal; three decisions are the founder's** (marked ★). Written in answer to the founder's
question "when do we stop researching and compete with real chip companies?". This is one main line with stage gates,
not a research list. Every date assumes the resources in §2; if a resource is missing, the date moves and the plan says by
how much.

## 1. Answers in one place
| Question | Answer |
|---|---|
| Bitcoin mining chips: can we compete? | **No (class F)** at any horizon in this plan. Leaders ship 3–5 nm silicon (≈ 15–20 pJ/hash at the wall). Our best is 5.98 nJ/hash PNR:sky130 and 0.197 nJ/hash PNR:asap7 (virtual node, core only). The gap is mostly process and capital (3 nm masks are tens of millions of $), not design. Mining is closed as a product goal. |
| Market to compete in | **Post-quantum cryptography (PQC) accelerator IP**, ML-KEM (FIPS 203) first, ML-DSA (FIPS 204) second, for IoT / secure-element / embedded SoCs. Reasons in §4. ★ |
| When does SHA-256d end? | **2026-12-31 at the latest**, by the measurable criteria in §3. If a criterion fails, the project still closes with a report of the failure. |
| First IP with commercial value (A) | **2027-09** (≈ 10 months): ML-KEM accelerator, RTL + formal/KAT verification + PPA + FPGA-measured, with an integration package. |
| First silicon validated (B) | **2028-03** (≈ 16 months): sky130 or gf180 shuttle test chip taped out 2027-06, measured on the bench. |
| Real competition (C) | **2029-06** (≈ 30 months), *only if* the §2 resources from month 9 exist. Without silicon money, a company and one human for customers, C is **not reachable** and the plan stops at an open, silicon-proven reference IP. |

## 2. Real capacity today and what is missing
Have:
- An open-PDK RTL → PNR flow (Yosys/OpenROAD, sky130 + asap7) with traced gate-level power.
- Formal equivalence (EXP-ER1, EQ-1) and independent audits.
- A cloud runner (Hetzner, ≈ 0.2 €/h per server, quota: 1 ccx33 + 1 cpx62) and AI agents working 24/7.

Missing, with the date each blocks:
| Missing | Needed for | Cost (estimate, verify before buying) | Blocks |
|---|---|---|---|
| FPGA board (e.g. Artix-7 / ECP5 class) | FPGA-measured IP (A) | ≈ 100–300 € once | A |
| Shuttle tapeout slot (Tiny Tapeout tiles ≈ hundreds of $; a full open-MPW style die ≈ thousands–10 k$) | silicon (B) | 0.5–10 k$ | B |
| Bench equipment to measure power (USB power meter / SMU, logic analyser) | silicon numbers | ≈ 200–1,000 € | B |
| Side-channel measurement (oscilloscope + probe, or a ChipWhisperer-class kit) | PQC IP is not sellable without SCA evidence | ≈ 300–3,000 € | C |
| Legal entity, IP licence template, website, one person for sales/support | licensing | company costs | C |
| Commercial-EDA cross-check (customers sign off with Synopsys/Cadence) | C (partly substituted by RTL-level IP + strong verification) | partner or EDA startup programme | C |

The SHA work showed real limits: wiring-heavy designs (AsicBoost) take 10+ h of detailed route on our servers, and no run
is signoff-clean yet. The roadmap schedules those as gates, not footnotes.

## 3. Stage gates (each has measurable exit criteria; a stage ends on its date even if it fails, with a failure report)

### Stage 0 — close SHA-256d (now → 2026-12-31)
Exit criteria (all measured, PNR:sky130 unless stated):
1. ARGE-M6/M7 reported and audited.
2. One "final" core = the best point of {RPS 1–4} × {AsicBoost N 1/4} × {voltage}, with:
   - signoff-clean at its declared clock: setup WNS ≥ 0, hold ≥ 0, DRC 0, antenna 0, max-slew/cap 0;
   - final netlist gate-level FUNCTIONAL;
   - traced energy/hash and density on one Pareto chart.
3. Formal: stage equivalence (done, EQ-1) + bounded wiring check.
4. One-command reproduction; a public technical report.
Deliverable: "SAVRAN SHA-256d core v1" reference + report. Not a product.

### Stage 1 — platform generalisation, driven by the target workload (2027-01 → 2027-03, 3 months)
Not a new research topic: these are the pieces the PQC IP needs.
- DSE engine v2 (see §5): workload descriptor, golden-model plug-in, parametric RTL generator interface, calibrated
  SYNTH→PNR surrogate, multi-objective search, automatic audit gates.
- SHA-3/Keccak core (ML-KEM's hash; reuses all SHA-2 know-how) and an NTT/polynomial-multiplier generator.
Exit criteria:
- the same engine produces Pareto fronts for SHA-256 and Keccak without code changes outside their workload folders;
- Keccak-f[1600] FUNCTIONAL against FIPS 202 vectors and formally equal to a reference per round (as EQ-1);
- NTT unit FUNCTIONAL against a Python reference for ML-KEM parameters (q = 3329, n = 256).

### Stage 2 — ML-KEM accelerator IP v1 (2027-04 → 2027-09, 6 months) → **date A**
- RTL generator for ML-KEM-512/768/1024 (KeyGen/Encaps/Decaps), constant-time by construction, AXI-Lite/APB wrapper.
- Verification:
  - every NIST Known-Answer Test passes;
  - formal: NTT butterfly equivalence, no secret-dependent control flow (information-flow check);
  - random co-simulation against a reference implementation.
- PPA: PNR:sky130 and PNR:asap7, traced power; FPGA-measured latency and power on the board.
Exit criteria (the commercial bar):
- on the same FPGA family, within 1.5× of the best published open/academic ML-KEM accelerator in area×latency (citation
  table in the report);
- on sky130, area and latency at least equal to published 130/180 nm academic results;
- no audit finding open.
Deliverable A: licensable package (RTL, testbench, KAT suite, integration guide, PPA datasheet labelled by evidence class).

### Stage 3 — silicon (tape-out 2027-06, measured 2028-03) → **date B** ★
- Test chip on an open shuttle (sky130 or gf180): ML-KEM core + SHA-256d final core + on-chip ring-oscillator/power monitors.
- Why invest then and not earlier: the ML-KEM core must already pass FPGA validation (Stage 2 mid-point), so silicon tests
  a known-good design and calibrates our PNR numbers (PNR → SILICON error = the platform's credibility).
Exit criteria:
- chip FUNCTIONAL on KATs;
- measured energy/operation and fmax within ±25 % of our PNR prediction, with the error reported either way;
- SHA-256d core measured too (SILICON label).

### Stage 4 — competitive product (2028-03 → 2029-06) → **date C** ★
- ML-DSA (FIPS 204) added; side-channel evaluation (TVLA, ≥ 1 M traces, first-order masked variant); ISO 26262 / FIPS
  140-3 readiness documents for customers.
Exit criteria:
- silicon-proven ML-KEM + ML-DSA IP;
- TVLA pass on the masked variant;
- PPA on a datasheet comparable in format to commercial PQC IP vendors and within their published range;
- ≥ 1 paying licence or a signed evaluation with a chip company.

## 4. Why PQC first (and not AI accelerators)
- **Demand with a deadline**: FIPS 203/204/205 were published in 2024. Government transition rules (e.g. CNSA 2.0)
  require PQC in new products through 2030–2035, so every secure SoC needs it.
- **Size fits our means**: an ML-KEM core is about 10⁴–10⁵ gates. It fits open shuttles and our flow; an AI accelerator
  needs large SRAM, a compiler and a software stack (years of work, crowded market: Arm, Cadence, Synopsys and dozens of
  start-ups).
- **Our measured strengths are exactly what this market pays for**: bit-exact verification, formal proofs, measured
  energy, constant-time and side-channel evidence.
- **Direct reuse**: SHA-2/SHA-3 cores, the traced-power and formal pipeline, the DSE engine.
- **Honest competition**: vendors exist (e.g. PQShield, Rambus, Secure-IC and others). We compete on verified,
  measured, transparent IP, not on scale. AI accelerators stay a later option (after date C), not a parallel project.

## 5. DSE engine → general architecture optimisation platform (built in Stage 1, used in 2–4)
1. Workload contract: descriptor (inputs, outputs, golden model, KAT/vector source, throughput unit), so a workload is a
   folder, not engine code.
2. Parametric RTL generators with declared knobs (unrolling, lanes, sharing, word width, memory banking).
3. Evaluation cascade with budgets: analytical → SIM → SYNTH → surrogate → selected PNR → traced power → FPGA.
4. Calibrated surrogate: PNR = f(SYNTH) per metric, refit after every PNR; prediction error tracked.
5. Multi-objective search (NSGA-II; Bayesian optimisation for continuous knobs) over the Pareto front, design memory
   with lineage.
6. Automatic gates: no point is reported unless FUNCTIONAL, labelled, and audited; failures stored with reasons.
7. Cloud scheduler: queues PNR jobs on Hetzner within quota and budget, collects results, deletes servers.

## 6. When are our numbers comparable with commercial parts?
- **Same-node academic comparison** (PNR vs published PNR/FPGA): Stage 2, 2027-09.
- **Commercial IP datasheets** (area kGE, cycles, throughput): Stage 2, against their published numbers, clearly labelled.
- **Silicon-to-silicon** (energy, fmax, area): only after date B, and only at the same or a similar node. A sky130 chip is
  never presented as competitive with a 5 nm product; IP customers port RTL to their node, so we compare
  normalised metrics (kGE, cycles, energy at a stated node).

## 7. Founder decisions needed (★)
1. Market: PQC accelerator IP first (recommended) — yes / no / other.
2. Budget envelope for Stage 2–3: FPGA board (≈ 100–300 €) by 2027-03 and a shuttle slot (0.5–10 k$) by 2027-05.
3. Whether to create the legal entity and licensing setup before date C (needed for the first paying licence).
