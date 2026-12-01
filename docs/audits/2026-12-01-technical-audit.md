# SAVRAN Virtual Chip — technical audit and position (2026-12-01)

Input: the founder's "Master technical audit, R&D and architecture discovery plan" (written with ChatGPT and Perplexity,
2026-12-01). The linked chat pages could not be read from this environment (login/JavaScript), so this audit answers the
pasted plan. Requested path was `docs/audit/`; the repo convention `docs/audits/` is used. Inventory:
`results/consolidated/experiment_inventory.csv` (26 rows, commit that added each report). Evidence classes A–F as in
CLAUDE.md; hardware labels SIM / SYNTH / PNR as in CLAUDE.md.

## 1. Answers to the audit questions

1. **RTL that exists** (`sha256-virtual-asic/rtl/`): `sha256_core` (iterative, UNROLL 1–16), `sha256_pipe`,
   `sha256_pipe_pc`, `sha256_pipe_csa` (generic compression pipelines), and the mining family: `sha256d_miner`
   (Miner Core: midstate + 3-round host precompute + early reject, II = 1, parameter RPS), `sha256d_miner_ab`
   (AsicBoost, N lanes share the hash-1 W chain), `sha256d_miner_jc` (job-constant FF removal), `sha256d_miner_da`
   (Intel-style round retiming, rejected). "Naive SHA-256d", "midstate" and "early reject" are **not separate cores**:
   midstate and early reject are both built into every miner (`sha256d_miner.sv`); a naive two-full-hash miner was never
   written because it is strictly dominated (it recomputes a constant first block and 3 extra rounds).
2. **Functional verification**: every core above is FUNCTIONAL against `golden/sha256_golden.py` in simulation (B). The
   golden model itself is checked against NIST vectors (`abc`, the 2-block vector), random messages vs `hashlib`, and the
   genesis block (`tests/test_golden.py`). CI covers core, pipe, pipe_pc, miner RPS 1/2/4, jc, ab (N4/RPS1, N2/RPS2), da.
   Gaps: CI does not run ab N4/RPS2 or N4/RPS4 (both pass locally, 2026-12-01); RPS=3 only by local run.
3. **Synthesis / PNR**: SYNTH:sky130 for all families. PNR:sky130 for Miner Core RPS 1, 2, 4 (EXP-0010, ARGE-M3, ARGE-M5)
   and slices; PNR:asap7 for RPS 1, 2 and AsicBoost N=4. ARGE-M6 (AB N=4 RPS=2) and ARGE-M7 (AB N=4 RPS=4) are in detailed
   route on Hetzner now.
4. **Reproducibility**: every PNR uses the pinned ORFS image digest, a config under `eda/pnr|asap7`, and a one-line server
   command; large outputs (netlist, SPEF) are on `pnr-results-*` branches. Weak points: EXP-0012 used `orfs:latest`;
   runs before 2026-12-01 do not record the cloned commit (template fixed).
5. **Estimates only (not measured)**: every SYNTH number (no wires, no clock tree; SYNTH→PNR energy factor ≈ ×2.1–2.2,
   two points), all asap7 numbers (predictive PDK, default activity), AB N=4 energy at SYNTH (derived, EXP-AB1-TP).
6. **Formal**: EXP-ER1 proves, for all inputs, that the RTL tail rounds 61–63 equal a FIPS reference and that the
   early-reject flag `e60 + IV7 == 0` loses no valid share for targets < 2^224 (A). It does **not** prove whole-pipeline
   equivalence RTL ↔ golden (that is simulation only), and it does not cover `sha256d_miner_da`.
7. **Critical gaps**: (a) no whole-design formal/equivalence for the miners (only simulation + flow LEC netlist↔netlist);
   (b) 109 antenna violations on RPS=4 and slew violations on all sky130 PNR runs — nothing is signoff-clean; (c) energy
   is single-corner (tt, 1.80 V), zero-delay (no glitch power), no voltage scaling; (d) the DSE engine is not used for the
   miner family (see 8).
8. **chip-design-engine real capability**: `dse.py` (92 lines) runs Optuna TPE over 12 configurations of the old
   compression cores (`core` UNROLL, `pipe`/`pipe_pc` STAGES), single objective (compressions/s/mm², SYNTH). It is a
   **parameter search**, not architecture discovery. `design_memory.jsonl` (35 records) is the valuable part: lineage
   (`parent_id`), mutation type, failure reasons. Every real discovery so far (RPS, AsicBoost sharing, JC, ER proof) was
   made by hand/agents and written into that memory afterwards.
9. **ARGE-M6**: started 2026-12-01 09:23 UTC (ccx33 178475080); at 13:10 UTC in detailed route (iteration 0, ~0.9 M
   violations, 27 GB). ARGE-M7 (cpx62 178476943) in detailed route, 0.32 M violations. Results: measured: no (pending).

## 2. Architectures (summary; numbers in the inventory)
| | Principle | Best evidence | Energy / hash | Density | Status |
|---|---|---|---|---|---|
| Miner Core RPS=1 | 61+61 rounds, 1 per stage, midstate, ER | PNR:sky130 | 11.0 nJ (flow) | 38.3 MH/s/mm² | baseline |
| RPS=2 | 2 rounds per stage (half the FFs) | PNR:sky130 traced | 7.94 nJ | 28.5 | measured |
| RPS=4 | 4 rounds per stage | PNR:sky130 traced | **5.98 nJ** | 18.2 | best sky130 energy |
| AsicBoost N=4 RPS=2 | 4 lanes share hash-1 W chain | PNR:asap7 (flow) | 0.197 nJ (asap7) | 15.22 GH/s/mm² (asap7) | sky130 pending (M6) |
| AsicBoost N=4 RPS=4 | combination | SIM only | — | — | pending (M7) |
| JC (job-const FFs) | drop constant FFs | SYNTH | — | +1 % | not kept |
| DA (retiming) | Intel pre-addition | SYNTH + slice | — | — | rejected |

`found` is a **candidate** flag (H7 == 0, valid only for target < 2^224); the RTL comments and ADR-007 already say the host
must recheck the full 256-bit target. This matches the plan's requirement.

## 3. Where I agree with the plan
- Audit before new RTL; keep failed experiments; separate SIM/SYNTH/PNR/gate/VCD/DRC/antenna/formal — all already in the
  repo's rules and now in one CSV with per-stage flags.
- Multi-objective Pareto instead of one winner; ADR-009 priorities (energy first, density second) unchanged.
- Cascade filter (analytical → SIM → SYNTH → selected PNR → traced power) — this is what the project already does by hand.

## 4. Where I disagree (technical)
1. **Core count 1…2048 as a DSE axis — low value now.** Independent cores do not share logic: energy/hash and hash/s/mm²
   of N copies equal those of one copy plus distribution overhead (nonce/job broadcast, result OR-tree, clock tree, power
   grid). That overhead is small for a mining core (a few hundred I/O bits per job, rare results) and our flow cannot model
   the parts that dominate at chip scale (package, I/O, PDN IR drop across a large die, yield). Proposal: one 2-core and one
   4-core PNR to *measure* the overhead, fit a model, and stop. Sweeping 12 values would cost PNR runs for ~no information.
2. **The "144-combination grid" mixes dependent axes.** RPS, AsicBoost N, UNROLL and STAGES are not independent: UNROLL /
   STAGES belong to the old compression cores and are superseded by RPS in the miner. The real miner space today is
   RPS {1,2,3,4,6,8} × N {1,2,4,8} × clock target × floorplan — ~24 points, of which SYNTH is cheap.
3. **Gemini for "alternative architectures" — doubtful.** We already run ChatGPT → Perplexity → Gemini (Ar-Ge masası,
   `ai-saasavran` repo); its useful output so far was literature with sources and the measurement-contract idea, not
   architectures. Three AIs proposing designs raises coordination cost; only measurements decide.
4. **"Commercial licensable IP" from SHA-256d — be honest.** The mining market is served by in-house 3–5 nm designs;
   an open sky130/asap7 miner core has no realistic licensing market (D/F). The commercial asset is the **method**:
   a reproducible, audited PPA-measurement and DSE pipeline (traced power, equal-tightness contract, evidence labels).
5. **Missing levers the plan does not mention** (all E unless noted):
   - **Clock + sequential power is 40–60 %** of every measured design → latch-based (two-phase) pipelines and clock gating
     of idle lanes are the biggest untested lever (Intel latch patent: ≈ −50 % sequential capacitance, literature, D).
   - **Voltage**: all sky130 numbers are at 1.80 V; mining ASICs run near threshold. sky130 ships lower-voltage library
     corners (to verify which); energy ∝ V², so a 1.8 → 1.6 V point alone would be ≈ −21 % (D, before timing).
   - **RPS × AsicBoost** combination (ARGE-M7 running) — not found in the open literature we reviewed (E until measured).
   - **Hash-2 schedule constants**: W8..W15 of hash 2 are padding constants; more of the hash-2 W chain can be folded
     (partially done; size the remaining share with the ablation method).
   - **Glitch power** at RPS=4 (deep logic) is unmeasured; a timing-annotated (SDF) gate simulation would settle whether
     RPS=4's gain survives.

## 5. DSE engine: current → target (details in `docs/plans/2026-12-01-dse-roadmap.md`)
Current: single-objective TPE over 12 obsolete configs. Target, in order of value per effort:
(1) extend the space to the miner family (RPS, N, clock target, util) and objectives (energy, density) with Optuna's
NSGA-II sampler (a few lines); (2) a calibrated surrogate: SYNTH traced energy × measured SYNTH→PNR factor (we have 2–4
calibration points; grows with every PNR); (3) cascade budgets (only Pareto-near SYNTH points go to PNR);
(4) hypothesis generation = structural mutations recorded in design memory (lane sharing, register removal, latch
conversion) proposed by agents and gated by SIM. MAP-Elites and full Bayesian optimisation are premature with < 15 PNR points.

## 6. Gemini and Google tools — where they could add measurable value
| Tool | Useful for | Measurable test | Verdict |
|---|---|---|---|
| Gemini (via Ar-Ge masası) | blind second review of a finished report, from summary numbers only (privacy rule) | give it the ASAP7-3 report; count real issues our auditor missed | worth one trial |
| Gemini literature search | papers with citations | precision of citations (do the sources say it?) | overlaps Perplexity |
| NotebookLM | founder reading papers/reports on the phone (audio summaries) | founder's use | useful for the founder, not for the R&D loop |
| Google AI Studio | API access | — | only if the zero-cost/limit rules of that repo allow |
| Jules (code agent) | — | — | duplicates Claude Code; would split the codebase; not recommended |
Claude already does repo-grounded work (code, runs, measurements, audits) better because it has the files and tools;
external AIs see only summaries.

## 7. Executive summary
- **Real level**: a working, reproducible open-PDK flow from RTL to PNR with traced power and an audit loop; the miner core
  family is FUNCTIONAL; best measured sky130 energy 5.98 nJ/hash (PNR:sky130, traced; RPS=4). Not signoff-clean, no silicon.
- **Strongest evidence**: ARGE-M3/M5 — PNR netlists that pass gate-level nonce scans, with traced power on extracted
  parasitics; and EXP-ER1's formal proof of early reject.
- **Three most critical gaps**: whole-design equivalence/formal; electrical signoff (antenna, slew); single-voltage,
  zero-delay energy.
- **Biggest opportunities**: RPS × AsicBoost (running), latch/clock gating, voltage scaling, multi-objective DSE.
- **First three tasks**: finish ARGE-M6/M7 (report + audit); add N4/RPS2 + N4/RPS4 to CI and extend `dse.py` to the miner
  family with NSGA-II on SYNTH (cheap, local); latch/clock-gating feasibility on a slice.
- **30 / 60 / 90 days**: see `docs/plans/2026-12-01-next-experiments.md`.
