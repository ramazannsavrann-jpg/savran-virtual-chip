# EXP-0012 plan — place-and-route of Miner Core at RPS=2 (sky130hd)

Status: **run 2026-11-27 21:53–23:21 UTC** → results `docs/benchmarks/2026-11-28-miner-rps2-pnr.md`. Written 2026-11-28.

## Question
EXP-0011 (SYNTH:sky130) says RPS=2 cuts energy per hash by ~40% for ~17% less density versus RPS=1.
Synthesis was ~2× optimistic on power and 33% on fmax for RPS=1 (EXP-0010). Does the saving survive layout?

## What is fixed (same as EXP-0010, for a fair comparison)
- RTL: `sha256-virtual-asic/rtl/sha256d_miner.sv`, top parameter `RPS=2` via ORFS `VERILOG_TOP_PARAMS`
  (checked locally with Yosys `chparam`: pre-optimisation flip-flop bits 96,969 → 48,969).
- Correctness: RPS=2 **FUNCTIONAL** (`run_miner_tests.py --rps 2`, in CI).
- Flow: OpenROAD-flow-scripts Docker `openroad/orfs:latest`, sky130hd, `CORE_UTILIZATION 40`, `PLACE_DENSITY 0.55`.
- Config: `eda/pnr/miner_rps2/` (config.mk, constraint.sdc). Server script: `eda/pnr/cloud_pnr.sh`
  with `__CONFIG__=miner_rps2`, `__NICK__=sha256d_miner_rps2`.

## What changes
- Clock target 10 ns (RPS=1 used 5 ns). RPS=2 synth fmax 121.6 MHz → expected PNR ~80 MHz (~12 ns).
- Energy per hash is computed as power × the SDC target period (power is reported at that clock; corrected after audit) (one nonce per clock), so the target clock
  does not bias the comparison much (dynamic energy per cycle is roughly period-independent).

## Acceptance
| Result | Meaning |
|---|---|
| PNR energy/hash ≤ 0.75 × RPS=1 PNR (≤ ~8.2 nJ vs 11.0 nJ) | Saving confirmed (≥ 25% after layout) → RPS=2 becomes the "low J/TH" line |
| between 0.75 and 0.90 | Partial; report as a range, try clock gating / latch next |
| > 0.90 | Rejected; record in design memory with the reason |
Also report: fmax, cell area, hashes/s/mm², power split (FF / clock tree / combinational), DRC count.

## Server and cost (Hetzner, project savran-pnr)
- Type CPX62 (16 vCPU, 32 GB), same as EXP-0010. Price after the June 2026 adjustment: **$0.2452 per hour**
  (Germany, excl. VAT, Hetzner docs). Expected run ~1–1.5 h (RPS=1 took 1 h 47 min with 2× the flip-flops)
  plus ~15 min setup → **≈ $0.50**. Hard cap in the script: 6 h → worst case **≈ $1.47**.
- Credit left on the account: about $25 minus the EXP-0010 cost.
- No mining on Hetzner, ever (contract). The server only runs OpenROAD and is deleted right after the push.

## Steps
1. Founder: create a new Hetzner API token (the old one was deleted) and give it to Claude.
2. Claude: generate a fresh repo-only deploy key; founder adds the public key to the repo (write access).
3. Claude: create the server with `cloud_pnr.sh` (placeholders filled), poll the `pnr-results-sha256d_miner_rps2` branch.
4. Claude: delete the server, write `docs/benchmarks/…-miner-rps2-pnr.md`, independent-auditor review.
5. Founder: delete the token and the deploy key.
