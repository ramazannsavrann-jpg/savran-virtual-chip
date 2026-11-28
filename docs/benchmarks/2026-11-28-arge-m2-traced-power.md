# ARGE-M2: traced switching activity vs vectorless power (Miner Core RPS=1 / RPS=2)

Date: 2026-11-28. Label: **SYNTH:sky130** (Yosys netlist, no wires, ideal clock, no clock tree; tt_025C_1v80, 1.80 V).
Contract: ADR-009, report A (power at the 5 ns clock, 1 hash per cycle, II=1 SIM). Status: audited (docs/audits/2026-11-28-ARGE-M2.md).
Origin: Ar-Ge masası #1 — "power uses default activity, not a real trace" was the biggest open gap.

## Method
1. Same Yosys flow as EXP-0011 (`synth_netlist.ys`, ABC -D 5000, `chparam RPS`), netlists in `eda/trace-power/out/` (not committed, 30–41 MB).
2. Cell models generated from the liberty `function`/`ff` groups (`yosys read_liberty` → `out/cells_sim.v`).
3. Gate-level simulation with Icarus Verilog (`eda/trace-power/run_trace_power.py`, `tb_gate.sv`): nonce scan on the
   Bitcoin genesis header from nonce 2083236693; fill 200 cycles (pipeline full after LAT), VCD window 150 cycles (750 ns).
4. Every output's nonce and H7 checked against the golden model, plus the `found` flag (set for the genesis nonce only). H0–H6
   are not outputs of the miner and are not compared.
5. OpenSTA `read_vcd` (`trace_power.tcl`, ORFS image `openroad/orfs@sha256:b7be8a1b…`) annotates all pins.
   RPS=1 log warns "activity propagation through registers did not converge after 50 passes"; with 0 unannotated pins
   the traced figure does not depend on propagation, the vectorless rows may.

## Netlist correctness (FUNCTIONAL on 226 / 286 consecutive nonces, gate level — new)
| Netlist | Consecutive nonces checked (nonce + H7) | Wrong | `found` flag errors | Genesis nonce found (H7 = 0) |
|---|---|---|---|---|
| RPS=1 (78,595 FF) | 226 | 0 | 0 | yes |
| RPS=2 (39,747 FF) | 286 | 0 | 0 | yes |
Until now only RTL was checked; on these windows the synthesized netlists themselves hash correctly (II=1, no gaps).

## Power at 5 ns (SYNTH:sky130)
| | RPS=1 | RPS=2 | RPS=2 vs RPS=1 |
|---|---|---|---|
| Pins annotated from the trace | 740,242 (0 unannotated) | 642,545 (0 unannotated) | |
| **Traced** total power | **1.08 W** | **0.750 W** | |
| Traced energy per hash | **5.40 nJ** | **3.75 nJ** | **-31%** |
| Traced split (seq / comb) | 78% / 22% | 61% / 39% | |
| Vectorless 0.25 (global override, identical to a pure vectorless run; EXP-0011 style) | 0.909 W → 4.55 nJ | 0.550 W → 2.75 nJ | -40% |
| Vectorless 0.5 (global override) | 1.18 W → 5.90 nJ | 0.777 W → 3.89 nJ | -34% |
| Vectorless 0.1 (global override) | 0.748 W → 3.74 nJ | 0.414 W → 2.07 nJ | -45% |
| Traced ÷ vectorless 0.25 | ×1.19 | ×1.36 | |

## Findings
- **Vectorless 0.25 under-estimates miner power by 19% (RPS=1) and 36% (RPS=2).** SHA-256 state and schedule data look
  random, and the VCD shows it: mean activity 0.43 (median 0.47) transitions per clock over all 1-bit signals, for both netlists
  (`logs/activity_rps*.log`, `vcd_activity.py`). Vectorless 0.5 rows are in `logs/sta_trace_rps*.log`.
- **The RPS=2 energy advantage shrinks but holds**: traced -31% vs the vectorless -40% claimed in EXP-0011. PNR with default
  activity (EXP-0012) said -27%, but that RPS=2 run used a 10 ns clock against RPS=1's 5 ns (82% vs 74% of the fmax
  period), outside ADR-009's ±5% tightness rule, so it is not a like-for-like PNR figure. All three agree on direction.
- The under-estimate is larger for RPS=2 because its share of combinational power is larger (39% vs 22%); combinational
  activity is what the 0.25 default misses most.
- **Not included: glitches** (zero-delay simulation). Glitch power grows with logic depth, so it should hit RPS=2 (two rounds
  per stage) harder than RPS=1; the real RPS=2 advantage may be below -31% (hypothesis, measured: no). Measuring glitches needs timing-annotated
  (SDF) simulation — open item.
- Absolute numbers are below PNR (11.0 nJ @5 ns / 8.03 nJ @10 ns, unequal tightness) because synthesis has no wires and no clock tree (EXP-0010: clock tree 28%).

## Consequences
- ADR-009: headline energy numbers use traced activity from now on; the vectorless default biases toward designs with
  more combinational logic per stage (higher RPS), so EXP-0011's RPS=3/4 synthesis gains (-53% / -60%) are optimistic.
- Next (ARGE-M3): traced activity on the **PNR** netlist (same testbench, SAIF/VCD from the placed design with real clock tree),
  starting with RPS=2 at equal clock tightness (EXP-0012 audit item) — cloud run.

## Reproduce
```
bash eda/trace-power/reproduce.sh 2   # and 1; synth ~4–8 min, gate sim ~6–14 min, STA ~3 min per RPS
```
The script sets RPS with `chparam` (as `rps_sweep.sh` does), downloads the liberty to `~/.cache/savran/`, uses the pinned
ORFS image digest, and the default window `--start` = genesis nonce − 200, `--fill 200`, `--win 150`.
Logs: `eda/trace-power/logs/sta_trace_rps{1,2}.log`. Verilator was tried first and ran out of memory (8 GB) on 200k cell
instances; Icarus compiles in 2–8 min.
