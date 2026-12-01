# DSE roadmap — from parameter search to architecture discovery (2026-12-01)

## Today (measured by reading the code)
`chip-design-engine/dse.py`: Optuna TPE, one objective (compressions/s/mm², SYNTH:sky130), space = `core` UNROLL
{1,2,4,8,16}, `pipe` STAGES {8,16,32,64}, `pipe_pc` STAGES {16,32,64}; cascade = Verilator FUNCTIONAL → SYNTH; every trial
appended to `design_memory.jsonl` (35 records, with parent_id / mutation_type / failure_reason). It does not know the
miner family, RPS, AsicBoost, power, or PNR. Classification: **parameter search** (not discovery).

## Step 1 — right space, right objectives (local + one cpx62 run)
- Space: miner family {sha256d_miner, sha256d_miner_ab} × RPS {1,2,3,4,6,8} × N {1,2,4,8} × clock target (continuous).
  Invalid combos filtered before any run (N only for `ab`; any RPS ≥ 1 is legal, stages = ceil(61/RPS) per hash).
- Objectives: energy/hash (traced SYNTH power, ARGE-M2 method) and hash/s/mm²; constraints: FUNCTIONAL, timing met.
- Sampler: Optuna `NSGAIISampler` (multi-objective; same library, no new dependency). Output: Pareto front + all trials.

## Step 2 — surrogate and budgets
- Fit PNR = f(SYNTH) per metric from the paired points we have (RPS 1/2/4 sky130; RPS 1/2/AB4 asap7) and every new PNR.
- Only SYNTH points within ε of the predicted PNR Pareto front go to PNR (budget: 2–4 PNR per round, not 144).
- Record prediction error per PNR; the surrogate is trusted only while its error stays below the effect sizes we rank on.

## Step 3 — hypothesis generation (discovery)
- Mutation operators on the RTL generator, each a recorded `mutation_type`: share-a-block-across-lanes (AsicBoost
  generalised), drop-job-constant-registers, rounds-per-stage, latch-conversion, precompute-move (host ↔ chip).
- Agents (chip-microarchitect, rtl-designer) propose; formal-verification-engineer gates with SIM/formal; only FUNCTIONAL
  candidates enter the optimiser. A "discovery" = a new structure that becomes Pareto-optimal at PNR (existing rule in
  HANDOFF, extended to two objectives).

## Not now (and why)
- MAP-Elites / quality-diversity: needs hundreds of evaluated designs; we have tens.
- Full Bayesian optimisation over continuous floorplan knobs: useful later for util/density/clock; small gain today.
- Core-count axis: measured once (MC-1), then modelled analytically.
