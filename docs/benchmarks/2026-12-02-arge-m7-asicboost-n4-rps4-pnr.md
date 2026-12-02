# ARGE-M7: AsicBoost Miner Core N=4 RPS=4 on sky130, full PNR + traced power

Date: 2026-12-02. Label: **PNR:sky130** (OpenROAD-flow-scripts, sky130hd, tt_025C_1v80, 1.80 V; extracted parasitics,
propagated clock tree). Contract: ADR-009. Baseline: ARGE-M5 (plain Miner Core RPS=4, same 18 ns target,
`docs/benchmarks/2026-12-01-arge-m5-rps4-equal-tightness-pnr.md`). Status: see `docs/audits/2026-12-02-ARGE-M7.md`.
**Headline: 5.27 nJ/hash (PNR:sky130, traced, tt_025C_1v80) as an absolute number.** The comparison with ARGE-M5 is
**outside the ADR-009 ±5 % tightness contract (−5.2 %) and therefore indicative only** (see confounder 1).
This is the combination of the two levers measured separately: rounds-per-stage 4 (best sky130 energy so far) and
AsicBoost lane sharing (ARGE-M6).

## Runs (one stopped, one complete)
- **Run 1 (stopped, kept as data):** config `eda/pnr/miner_ab_n4_rps4_t18`, util 40 / density 0.55, same as ARGE-M5.
  - Detailed route was still falling slowly when stopped (progress checks: ≈ 20.5 k at iteration 7, 15.7 k at
    iteration 16; the saved log tail shows iteration 18 at 31,543 mid-iteration). The founder decided to stop it at
    ≈ 21:20 UTC; the server was deleted at 23:13, ≈ 1.9 h (≈ 0.4 €) later. Total ≈ 13.6 h (≈ 2.8 €).
  - Record: `eda/pnr/results/sha256d_miner_ab_n4_rps4_t18_u40_stopped/` (last log tail only).
- **Run 2 (this result):** config `eda/pnr/miner_ab_n4_rps4_t18_u30`, util 30 / density 0.45, otherwise identical (same
  RTL, same 18 ns SDC, same pinned ORFS image).
  - Hetzner cpx62 178575475; flow 2026-12-01 23:14 → 2026-12-02 06:15 UTC (7 h 01 min, exit 0).
  - Traced-power step until 09:05 (gate simulation alone 2 h 25 min).
  - RAM + swap peak 37,147 MB; cloned commit 1708723. That template version did not yet record TRACE/AB_N in
    `run_info.txt`; the server ran TRACE=18.0, AB_N=4 (Reproduce section).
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
| **Density, cell area** | 18.2 MH/s/mm² | **19.2 MH/s/mm²** | +5.8 % (indicative) |
| Density, core area¹ | 9.95 MH/s/mm² (4.19 mm²) | 8.05 MH/s/mm² (19.65 mm²) | **−19 %** (util 30 vs 40) |
| Flow power at 18 ns (default activity) | 0.339 W | 1.19 W | |
| **Traced power at 18 ns** | 0.332 W | **1.17 W** | |
| **Traced energy per hash** (Report A = B, leakage 3.7 µW) | 5.98 nJ | **5.27 nJ** | −11.7 % (indicative, outside ±5 %) |
| Energy per hash, flow report | 6.10 nJ | 5.36 nJ | −12.2 % |
| Traced split seq / comb / clock | 24 / 60 / 16 % | 21.8 / 63.6 / 14.5 % | |
| Routing DRC (final) / antenna | 0 / 109 nets, 113 pins | **0 / 19 nets, 22 pins** | |
| Max slew / max cap violations | 1,140 / 126 | 2,341 / 239 | |
| Setup violations at the 18 ns target | 1,993 endpoints (WNS −5.97 ns) | 9,590 endpoints (WNS −7.29 ns) | |

¹ Core area = cell-type total incl. fill and tap (`6_report.log`), the ARGE-M5 definition.

Energy: 1.17 W × 18 ns ÷ 4 = 5.27 nJ. Mean switching activity is 0.415 per 18 ns cycle. The flow-power report converged
(no STA-2402, unlike ARGE-M5).

## What this means
- **5.27 nJ/hash is the lowest sky130 energy measured in this project at PNR with traced power at tt_025C_1v80.**
  - Lower sky130 numbers exist only at other stages or corners: SYNTH:sky130 traced RPS=4 2.73 nJ (ARGE-M4, no
    wires/clock tree), and VDD-1 RPS=4 at ss_n40C 1.28 V, 2.66 nJ (a different corner, re-timed STA).
  - Against RPS=2 (7.94 nJ, ARGE-M3) it is −34 %.
- **Against RPS=4 (ARGE-M5) the change is −11.7 % energy and +5.8 % cell-area density.** This comparison is outside
  the ADR-009 tightness contract (−5.2 %), so it is indicative, not a contract result. The direction matches ARGE-M6:
  AsicBoost N=4 RPS=2 gave −13.8 % within contract. The FF saving per hash is the same (−23 %), which suggests, but does
  not prove, that the AsicBoost gain is about independent of RPS.
- **Scope, as in ARGE-M6:** core-area density is −19 % (util 30 vs 40). For an IP block the cell-area figure applies;
  for a chip, the core-area figure.
- The ADR-009 energy target (< 7.5 nJ) is met; the density target (> 45 MH/s/mm²) is not.
- Fewer antenna violations (19 nets vs 109) come with the lower utilisation. The design is still not signoff-clean:
  antenna, slew/cap, and the 18 ns target missed by design.
- Voltage scaling (VDD-1) was measured on the RPS=4 netlist, not on this one; applying it here is a class-D estimate.

## Confounders
1. **Clock tightness 0.712 vs 0.751 = −5.2 %**, just outside the ADR-009 ±5 % band. AsicBoost N=4 RPS=4 is the more
   over-constrained design, which costs it some timing-repair area and power, so the gap likely favours the baseline.
   It is still outside the contract. A run at a target of ≈ 19 ns (tightness ≥ 0.713) would turn the comparison into
   an ADR-009 result (not run; Hetzner paused by the founder).
2. **Utilisation 30 % vs 40 %:** chosen after run 1 routed too slowly at util 40 (stopped, not proven unroutable). Its
   own effect on energy is not separated.
3. **Antenna diodes:** 23,154 antenna cells are in the layout but not in the simulated netlist. By the ARGE-M6 bound
   (≈ 0.88 fF each) that is ≈ 20 pF, ≈ 0.8 mW at this activity and clock: ≈ 0.07 % of 1.17 W, so negligible.
4. **Zero-delay VCD:** glitch power is not included. Sensitivity (auditor): +30 % on combinational power in both
   designs gives 6.28 vs 7.05 nJ, −10.9 %, so the direction holds.
5. **Machine:** ARGE-M5 ran on a ccx33 (8 threads), this run on a cpx62 (16 threads). OpenROAD results can vary
   slightly with thread count.

## Cost
- Run 1 ≈ 13.6 h on cpx62 (≈ 2.8 €).
- Run 2 ≈ 10 h 07 min (≈ 2.1 €, 23:12 → 09:19).
- Both servers (178476943, 178575475) were deleted; `hetzner.py delete` confirmed each deletion against the API
  (times and costs in HANDOFF.md; ≈ 2.3 € for run 2 if billed per started hour).

## Reproduce
```
python3 eda/cloud/hetzner.py create --name <n> --type cpx62 --template eda/pnr/cloud_pnr_http.sh \
  --set REF=arge-m7 --set CONFIG=miner_ab_n4_rps4_t18_u30 --set SWAP_GB=64 --set TIMEOUT=0 --set TRACE=18.0 --set AB_N=4
git fetch origin pnr-results-sha256d_miner_ab_n4_rps4_t18_u30   # 6_final.v/.sdc (gzip)
```

Novelty: AsicBoost (Hanke, arXiv:1604.00575; BIP 310) and partial unrolling (RPS; Lien/Grembowski/Gaj CT-RSA 2004)
are each known; reviewed sources: `docs/research/2026-11-27-sha256d-asic-literature.md`. Commercial miners very likely
combine AsicBoost with pipelined cores but publish no open PNR data. Their combination on a fully
pipelined core with measured PNR energy was not found in the open literature we reviewed (class C for the
measurement). The combination is a direct application of known techniques, not a new method.
