# ARGE-M6: AsicBoost Miner Core N=4 RPS=2 on sky130, full PNR + traced power

Date: 2026-12-02. Label: **PNR:sky130** (OpenROAD-flow-scripts, sky130hd, tt_025C_1v80, 1.80 V; extracted parasitics,
propagated clock tree). Contract: ADR-009. Baseline: ARGE-M3 (plain Miner Core RPS=2, same 9 ns target,
`docs/benchmarks/2026-11-28-arge-m3-rps2-equal-tightness-pnr.md`). Status: see the audit
`docs/audits/2026-12-02-ARGE-M6.md`.

## Runs (one failed, one complete)
- **Run 1 (stopped, kept as data):** config `eda/pnr/miner_ab_n4_t9`, util 40 / density 0.55, same as ARGE-M3.
  - Detailed route was still falling slowly (87,120 → 86,220) during iteration 10 when it was stopped by the founder's
    decision after ≈ 10 h (≈ 2.2 €). Earlier iteration counts (≈ 0.9 M, 663,881, 631,818) come from progress checks; the
    saved record (`eda/pnr/results/sha256d_miner_ab_n4_t9_u40_stopped/`) holds only the last log tail.
  - Likely cause (hypothesis, no congestion map saved): wiring demand, since the 4 lanes read one shared hash-1
    message-schedule (W) window. Run 2's global route at util 30 shows almost no overflow; util 28/33/36 global-route
    runs (UTIL-1) are queued to measure the routability limit.
- **Run 2 (this result):** config `eda/pnr/miner_ab_n4_t9_u30`, util 30 / density 0.45, otherwise identical
  (same RTL, same 9 ns SDC, same pinned ORFS image).
  - Server: Hetzner ccx33 178549826, flow 2026-12-01 19:13 → 2026-12-02 03:48 UTC (8 h 35 min, exit 0).
  - Traced-power step on the same server until 04:56. RAM + swap peak 64,179 MB. Cloned commit 9cd639f.
  - Results: `eda/pnr/results/sha256d_miner_ab_n4_t9_u30/`; logs `eda/trace-power/logs/*_pnr_t9_ab_n4_u30.log`.
  - Netlist + SDC on branch `pnr-results-sha256d_miner_ab_n4_t9_u30`. The SPEF exceeded the template's 150 MB file
    limit and was not kept (measured: no for later re-timing).

## Correctness
- RTL N=4 RPS=2 FUNCTIONAL (SIM): golden-model test, run locally and in the manually triggered `rtl` CI job (not on push). Every round stage proven equal to FIPS 180-4 (EQ-1).
- **Placed-and-routed netlist, gate level:** Icarus nonce scan on 286 nonces × 4 lanes gave 1,144 / 1,144 lane outputs
  matching the golden model. The genesis nonce was seen on lane 0, with 0 `found`-flag errors
  (`gate_sim_pnr_t9_ab_n4_u30.log`). Zero-delay simulation.
- Flow LEC (synthesised vs final netlist): IDENTICAL.

## Results (PNR:sky130)
| | RPS=2, ARGE-M3 (util 40) | **AsicBoost N=4 RPS=2 (util 30)** | Change |
|---|---|---|---|
| Target / achieved period | 9.0 / 12.55 ns | 9.0 / **12.95 ns** (WNS −3.95 ns) | |
| Clock tightness (target ÷ achieved) | 0.717 | 0.695 | −3.1 % (inside ADR-009 ±5 %) |
| Hashes per clock (SIM) | 1 | 4 | |
| Throughput | 79.7 MH/s | **308.8 MH/s** | ×3.88 |
| Flip-flops (synthesis) | 39,747 | 122,694 (30,674 per hash) | −22.8 % per hash |
| Cell (design) area | 2.797 mm² | 9.877 mm² (2.469 per hash) | −11.7 % per hash |
| **Density, cell area** | 28.5 MH/s/mm² | **31.3 MH/s/mm²** | **+9.8 %** |
| Density, core area¹ | 15.3 MH/s/mm² (5.215 mm²) | 12.9 MH/s/mm² (24.01 mm²) | **−16 %** (util 30 vs 40) |
| Flow power at 9 ns (default activity) | 0.896 W | 3.08 W | |
| **Traced power at 9 ns** | 0.882 W | **3.04 W** | |
| **Traced energy per hash** (Report A = Report B, leakage 4.4 µW) | 7.94 nJ | **6.84 nJ** | **−13.8 %** |
| Energy per hash, flow report | 8.06 nJ | 6.93 nJ | −14.1 % |
| Traced split seq / comb / clock | 34 / 44 / 22 % | 30.9 / 48.5 / 20.5 % | |
| Routing DRC (final) / antenna nets | 0 / 43 | 0 / 48 (51 pins) | |
| Max slew / max cap violations | 1,165 / 86 | 1,256 / 122 | |
| Setup violations at the 9 ns target | many (WNS −3.55 ns) | 12,632 endpoints (WNS −3.95 ns) | |

¹ Core area = cell-type total incl. fill and tap (`6_report.log`), the ARGE-M5 definition; for this run it equals the
floorplan core area (24,005,589.5 µm², `2_1_floorplan.log`). The design's final utilisation is 41 %; timing repair grew it from
the 30 % target.

Energy: 3.04 W × 9 ns ÷ 4 hashes = 6.84 nJ. Mean switching activity is 0.421 per 9 ns cycle (`activity_*.log`, now
logged with the correct period). Leakage is 4.4 µW, negligible.

## What this means
- **Scope of the result (ADR-009 asks for both core and cell area at PNR):** at equal tightness ±5 %, AsicBoost N=4
  RPS=2 gives **−13.8 % energy per hash (traced) and +9.8 % cell-area density**, but **−16 % core-area density**,
  because it needed util 30 against the baseline's util 40. It improves energy and cell-area density; on core area it
  loses. Cell-area density is the right measure for an IP block placed inside a customer's floorplan. Core or die area
  is the right measure for a chip. Both are reported, and neither is the only headline.
- The gains match the earlier predictions in direction and size:
  - SYNTH:sky130: −15.6 % derived, +16 %;
  - PNR:asap7 (flow): −12.8 %, +8.8 %.

  As in asap7, sharing the W chain saves about 23 % of flip-flops and 12 % of cell area per hash, and the slightly lower
  clock rate eats part of the area gain.
- **The price is wiring.** At util 40 the router had not cleared the design after 10 iterations (run 1). Run 2 routed
  cleanly at util 30. The highest routable utilisation is being measured (UTIL-1); until then, the core-area penalty is
  an upper bound.
- Best sky130 energy remains RPS=4 (5.98 nJ, ARGE-M5). The AsicBoost + RPS=4 combination (ARGE-M7, util 30) is running.
- Not signoff-clean: 48 antenna nets and slew/cap violations remain, and the 9 ns target is missed by design (equal
  tightness method).

## Confounders
1. **Utilisation 30 % vs 40 %:** forced by routability. More whitespace means longer wires: more wire capacitance, but
   less timing-repair pressure. Its net effect on energy is not measured here; a util-30 RPS=2 run would isolate it
   (≈ 2 h on a server, not run).
2. **Clock tightness** 0.695 vs 0.717 (−3.1 %). AsicBoost is slightly more over-constrained; this works against it.
3. **Antenna diodes:** as in ARGE-M3/M5, the simulated netlist has no antenna diode instances. This run has 26,006
   antenna cells (RPS=2: 7,181; about the same per hash). The auditor's bound: 0.878 fF each, 22.8 pF in total,
   ≈ 1.7 mW, at most 0.14 % of 3.04 W, so negligible.
4. **Zero-delay VCD:** glitch power is not included. AsicBoost spends a larger share in combinational logic
   (48.5 % vs 44 %). If glitches added 30 % to combinational power in both designs, the gain would shrink to
   ≈ −12.8 % (auditor's estimate), still a win; glitch power is not measured.
5. **Machine:** run 2 used a ccx33 (8 threads); ARGE-M3 used a cpx62 (16 threads). OpenROAD results can vary slightly
   with thread count.

## Cost
Run 1 ≈ 10 h on ccx33 (≈ 2.2 €), run 2 ≈ 10 h 15 min (≈ 2.3 €, 19:11 → 05:26; ≈ 2.4 € if billed per started hour).
Both servers (178475080, 178549826) were deleted, and `hetzner.py delete` confirmed each deletion against the API
(recorded in HANDOFF.md).

## Reproduce
```
python3 eda/cloud/hetzner.py create --name <n> --type ccx33 --template eda/pnr/cloud_pnr_http.sh \
  --set REF=arge-m6 --set CONFIG=miner_ab_n4_t9_u30 --set SWAP_GB=64 --set TIMEOUT=0 --set TRACE=9.0 --set AB_N=4
git fetch origin pnr-results-sha256d_miner_ab_n4_t9_u30   # 6_final.v/.sdc (gzip); SPEF not kept (> 150 MB)
```
The server run used TRACE=9.0 and AB_N=4 (template at commit 9cd639f); `run_info.txt` now records both values.

Novelty: none claimed for AsicBoost itself (Hanke, arXiv:1604.00575; BIP 310). This report measures its effect on this
core after full PNR on an open, manufacturable PDK, with traced power.
