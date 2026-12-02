# ARGE-M7: AsicBoost Miner Core N=4 RPS=4 on sky130, full PNR + traced power

Date: 2026-12-02. Label: **PNR:sky130** (OpenROAD-flow-scripts, sky130hd, tt_025C_1v80, 1.80 V; extracted parasitics,
propagated clock tree). Contract: ADR-009. Baseline: ARGE-M5 (plain Miner Core RPS=4, same 18 ns target,
`docs/benchmarks/2026-12-01-arge-m5-rps4-equal-tightness-pnr.md`). Status: see `docs/audits/2026-12-02-ARGE-M7.md`.
This is the combination of the two levers measured separately: rounds-per-stage 4 (best sky130 energy so far) and
AsicBoost lane sharing (ARGE-M6).

## Runs (one stopped, one complete)
- **Run 1 (stopped, kept as data):** config `eda/pnr/miner_ab_n4_rps4_t18`, util 40 / density 0.55, same as ARGE-M5.
  - Detailed route was falling by about 100 violations per iteration (≈ 20.5 k at iteration 7 → 15.7 k at iteration 16).
  - Stopped by the founder's decision after ≈ 13.6 h (≈ 2.8 €).
  - Record: `eda/pnr/results/sha256d_miner_ab_n4_rps4_t18_u40_stopped/` (last log tail only).
- **Run 2 (this result):** config `eda/pnr/miner_ab_n4_rps4_t18_u30`, util 30 / density 0.45, otherwise identical (same
  RTL, same 18 ns SDC, same pinned ORFS image).
  - Hetzner cpx62 178575475; flow 2026-12-01 23:14 → 2026-12-02 06:15 UTC (7 h 01 min, exit 0).
  - Traced-power step until 09:05 (gate simulation alone 2 h 25 min).
  - RAM + swap peak 37,147 MB; cloned commit 1708723.
  - Results: `eda/pnr/results/sha256d_miner_ab_n4_rps4_t18_u30/`; logs `eda/trace-power/logs/*_pnr_t18_ab_n4_u30.log`.
  - Netlist + SDC on branch `pnr-results-sha256d_miner_ab_n4_rps4_t18_u30`. SPEF not kept (> 150 MB template limit).

## Correctness
- RTL N=4 RPS=4 FUNCTIONAL (SIM): golden-model test, run locally and in the manual `rtl` CI job. All round stages were
  proven equal to FIPS 180-4 (EQ-1).
- **Placed-and-routed netlist, gate level:** 316 nonces × 4 lanes gave 1,264 / 1,264 lane outputs matching the golden
  model, 0 gaps, genesis nonce seen on lane 0, 0 `found`-flag errors (`gate_sim_pnr_t18_ab_n4_u30.log`). Zero-delay.
- Flow LEC (synthesised vs final netlist): IDENTICAL.

## Results (PNR:sky130)
| | RPS=4, ARGE-M5 (util 40) | **AsicBoost N=4 RPS=4 (util 30)** | Change |
|---|---|---|---|
| Target / achieved period | 18.0 / 23.97 ns | 18.0 / **25.29 ns** (WNS −7.29 ns) | |
| Clock tightness (target ÷ achieved) | 0.751 | 0.712 | **−5.2 % (just outside ADR-009 ±5 %)** |
| Hashes per clock (SIM) | 1 | 4 | |
| Throughput | 41.7 MH/s | **158.2 MH/s** | ×3.79 |
| Flip-flops (synthesis) | 20,328 | 62,955 (15,739 per hash) | −22.6 % per hash |
| Cell (design) area | 2.295 mm² | 8.227 mm² (2.057 per hash) | −10.4 % per hash |
| **Density, cell area** | 18.2 MH/s/mm² | **19.2 MH/s/mm²** | **+5.8 %** |
| Density, core area¹ | 9.95 MH/s/mm² (4.19 mm²) | 8.05 MH/s/mm² (19.65 mm²) | **−19 %** (util 30 vs 40) |
| Flow power at 18 ns (default activity) | 0.339 W | 1.19 W | |
| **Traced power at 18 ns** | 0.332 W | **1.17 W** | |
| **Traced energy per hash** (Report A = B, leakage 3.7 µW) | 5.98 nJ | **5.27 nJ** | **−12.0 %** |
| Energy per hash, flow report | 6.10 nJ | 5.36 nJ | −12.2 % |
| Traced split seq / comb / clock | 24 / 60 / 16 % | 21.8 / 63.6 / 14.5 % | |
| Routing DRC (final) / antenna | 0 / 109 nets, 113 pins | **0 / 19 nets, 22 pins** | |
| Max slew / max cap violations | 1,140 / 126 | 2,341 / 239 | |
| Setup violations at the 18 ns target | (WNS −5.97 ns) | 9,590 endpoints (WNS −7.29 ns) | |

¹ Core area = cell-type total incl. fill and tap (`6_report.log`), the ARGE-M5 definition.

Energy: 1.17 W × 18 ns ÷ 4 = 5.27 nJ. Mean switching activity is 0.415 per 18 ns cycle. The flow-power report converged
(no STA-2402, unlike ARGE-M5).

## What this means
- **New lowest sky130 energy at 1.80 V in this project: 5.27 nJ/hash** (PNR:sky130, traced). That is −12.0 % against
  RPS=4 and −34 % against RPS=2 (7.94 nJ), all at equal tightness ±5 % except this point (see confounder 1). With
  VDD-1's ss-corner voltage scaling (−53 % from 1.76 to 1.28 V within ss_n40C) this lever would stack further.
  That is not measured on this netlist; the estimate is class D.
- **The two levers stack.** Sharing the W chain saves about the same share as with RPS=2 (FF −23 % per hash; energy
  −12.0 % vs −13.8 %), so the AsicBoost gain is roughly independent of RPS.
- **Scope, as in ARGE-M6:**
  - energy −12.0 % and cell-area density +5.8 % are gains;
  - core-area density is −19 %, because util 30 was needed against util 40.
  For an IP block the cell-area figure applies; for a chip, the core-area figure.
- The ADR-009 energy target (< 7.5 nJ) is met by a wider margin; the density target (> 45 MH/s/mm²) is not.
- Fewer antenna violations (19 nets vs 109) come with the lower utilisation, but the design is still not signoff-clean:
  antenna, slew/cap, and the 18 ns target missed by design.

## Confounders
1. **Clock tightness 0.712 vs 0.751 = −5.2 %**, just outside the ADR-009 ±5 % band. AsicBoost N=4 RPS=4 is the more
   over-constrained design, which costs it some timing-repair area and power. The comparison therefore slightly favours
   the baseline, but it is formally outside the contract. A run with the target scaled to ≈ 19 ns would restore equal
   tightness (not run; Hetzner paused by the founder).
2. **Utilisation 30 % vs 40 %**: forced by routability (run 1); its own effect on energy is not separated.
3. **Antenna diodes:** 23,154 antenna cells are in the layout but not in the simulated netlist. By the ARGE-M6 bound
   (≈ 0.88 fF each) that is ≈ 20 pF, ≈ 0.8 mW at this activity and clock: ≈ 0.07 % of 1.17 W, so negligible.
4. **Zero-delay VCD:** glitch power is not included. The combinational share is high (63.6 % vs 60 %); a glitch
   penalty would hit both designs.
5. **Machine:** cpx62 for both ARGE-M5 and this run (16 threads), but a different server instance.

## Cost
- Run 1 ≈ 13.6 h on cpx62 (≈ 2.8 €).
- Run 2 ≈ 10 h 07 min (≈ 2.1 €, 23:12 → 09:19).
- Both servers (178476943, 178575475) were deleted; `hetzner.py delete` confirmed each deletion against the API.

## Reproduce
```
python3 eda/cloud/hetzner.py create --name <n> --type cpx62 --template eda/pnr/cloud_pnr_http.sh \
  --set REF=arge-m7 --set CONFIG=miner_ab_n4_rps4_t18_u30 --set SWAP_GB=64 --set TIMEOUT=0 --set TRACE=18.0 --set AB_N=4
git fetch origin pnr-results-sha256d_miner_ab_n4_rps4_t18_u30   # 6_final.v/.sdc (gzip)
```

Novelty: AsicBoost (Hanke 2016, BIP 310) and partial unrolling (RPS) are each known. Their combination on a fully
pipelined core with measured PNR energy was not found in the open literature we reviewed (class C for the
measurement). The combination is a direct application of known techniques, not a new method.
