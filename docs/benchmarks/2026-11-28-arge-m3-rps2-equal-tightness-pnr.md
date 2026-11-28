# ARGE-M3: RPS=2 Miner Core at equal clock tightness, PNR + traced power

Date: 2026-11-28. Label: **PNR:sky130** (OpenROAD-flow-scripts, sky130hd, tt_025C_1v80, 1.80 V; extracted parasitics,
propagated clock tree). Contract: ADR-009. Status: audited (`docs/audits/2026-11-28-ARGE-M3.md`).
Closes the EXP-0012 audit item (RPS=2 had run at a looser clock than RPS=1).

## Run
- Config `eda/pnr/miner_rps2_t9` (same RTL and flow as EXP-0010/0012; RPS 2; SDC 9.0 ns). Hetzner cpx62 (16 vCPU),
  12:06–13:30 UTC (1 h 24 min, exit 0), pinned ORFS image `openroad/orfs@sha256:b7be8a1b…`. Server deleted after the run.
- Results: `eda/pnr/results/sha256d_miner_rps2_t9/` (`6_finish.rpt` with WNS/TNS, report log, run info); final netlist/SPEF/SDC on branch
  `pnr-results-sha256d_miner_rps2_t9` (gzip, 85 MB SPEF).

## Clock tightness (ADR-009 ±5 %)
| | Target | WNS | Achieved period | Target ÷ achieved |
|---|---|---|---|---|
| RPS=1 (EXP-0010) | 5.0 ns | -1.79 ns | 6.79 ns | 0.736 |
| RPS=2 (this run) | 9.0 ns | -3.55 ns (`6_finish.rpt:10`) | 12.55 ns | 0.717 |
Relative difference 2.6 % → equal tightness. (EXP-0012 RPS=2 at 10 ns was 0.822, outside the rule.)

## Results (PNR:sky130)
| | RPS=1 (EXP-0010) | RPS=2 (this run) | RPS=2 vs RPS=1 |
|---|---|---|---|
| fmax | 147.4 MHz | **79.7 MHz** | -46 % |
| Throughput (1 hash/cycle, SIM) | 147.4 MH/s | 79.7 MH/s | |
| Cell area | 3.85 mm² | **2.80 mm²** (54 % utilisation) | -27 % |
| Density (cell area) | 38.3 MH/s/mm² | **28.5 MH/s/mm²** | -26 % |
| Density (core area) | 20.3 MH/s/mm² | 15.4 MH/s/mm² | -24 % |
| Flow power report (ORFS default activity) at target clock | 2.20 W @ 5 ns | 0.896 W @ 9 ns | |
| Energy per hash, flow report (ADR-009 Report A) | 11.0 nJ | **8.06 nJ** | **-27 %** |
| **Traced** power (gate-level nonce scan, SPEF) @ 9 ns | measured: no | **0.882 W** | |
| **Traced energy per hash** (ADR-009 Report A) | measured: no | **7.94 nJ** | |
| Traced split seq / comb / clock | | 34 % / 44 % / 22 % | |

Energy per hash is dynamic power × period; leakage is 1.2 µW (negligible), so Report B (at fmax) equals Report A within
rounding for both designs. Report B was derived from this, not run separately.

## Traced power on the placed design (new)
- The final PNR netlist (Yosys + OpenROAD: 39,747 FF, buffers and clock tree inserted) was simulated at gate level with
  Icarus at the 9 ns clock (`run_trace_power.py --period-ns 9.0`): **286/286 consecutive nonces correct (nonce + H7),
  `found` flag correct, genesis nonce found** → the placed-and-routed netlist is zero-delay gate-level FUNCTIONAL on this
  286-nonce window
  (`eda/trace-power/logs/gate_sim_pnr_t9.log`).
- OpenSTA with the flow's SDC, propagated clock and the extracted SPEF, VCD annotation 764,002 pins, 0 unannotated
  (`eda/trace-power/logs/sta_trace_pnr_t9.log`). Zero-delay simulation: glitches not included. The simulated netlist has
  no ANTENNA diode instances (SPEF nets `ANTENNA_*` not found, STA-1648/1650 warnings), so diode capacitance is missing
  from the traced figure.
- **Traced 0.882 W vs the flow's own report 0.896 W (-1.6 %)**: for RPS=2 at PNR, the ORFS default activity lands close
  to the real nonce-scan activity. Whether this holds for other designs (RPS=1 included) is not shown. The large
  under-estimate found in ARGE-M2 belongs to `set_power_activity -global 0.25` (here 0.652 W, -26 %).
- Global vectorless rows in the same log: 0.1 → 0.483 W, 0.25 → 0.652 W, 0.5 → 0.934 W.

## What this means
- At equal tightness RPS=2 saves **27 % energy per hash** (flow-report method, not traced) for **26 % less density**.
  The RPS=2 trace validates only RPS=2's flow number (7.94 vs 8.06 nJ); RPS=1's flow power (its activity propagation did
  not converge after 50 passes, `eda/pnr/results/miner/6_report.log`) is untraced, so the -27 % is flow-report method only.
- Best energy so far: **RPS=2, 7.94 nJ/hash traced (PNR:sky130)**. ADR-009 provisional target (< 7.5 nJ and > 45 MH/s/mm²
  in one design): not met — energy 6 % above, density 37 % below.
- Same-node reference (from HANDOFF, not re-measured): ASICMiner 130 nm silicon ≈ 7.58 nJ/hash at 1.05 V. Not comparable
  as a claim (different voltage, SILICON vs PNR); recorded for orientation only.

## Reproduce
```
# PNR: eda/pnr/cloud_pnr.sh with __CONFIG__=miner_rps2_t9 __NICK__=sha256d_miner_rps2_t9 (Hetzner cpx62, ~1.5 h)
git fetch origin pnr-results-sha256d_miner_rps2_t9   # 6_final.{v,spef,sdc}.gz
python3 eda/trace-power/run_trace_power.py --net <6_final.v> --tag pnr_t9 --period-ns 9.0      # ~15 min
docker run ... -e NET=<6_final.v> -e SDC=<6_final.sdc> -e SPEF=<6_final.spef> -e VCD=eda/trace-power/out/sim_pnr_t9/trace.vcd \
  -e SCOPE=tb_gate/dut/u openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510 \
  /OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad -exit eda/trace-power/trace_power.tcl
```
