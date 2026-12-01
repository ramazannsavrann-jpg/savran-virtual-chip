# VDD-1: supply-voltage sweep of the placed RPS=4 Miner Core (and RPS=2), traced power

Date: 2026-12-01. Status: audited (`docs/audits/2026-12-01-VDD-1.md`), fixes applied. Label per number:
**`PNR:sky130 (tt-implemented), STA @ <corner>`**, i.e. PNR:sky130 re-timed at other library corners — the netlist, SPEF and clock tree are the
ARGE-M5 (RPS=4, `pnr-results-sha256d_miner_rps4_t18`) and ARGE-M3 (RPS=2, `pnr-results-sha256d_miner_rps2_t9`) results,
placed and sized for tt 1.80 V. They are not re-optimised for each voltage. Evidence class **C** (simulation/STA).
Runs: local workspace (4 vCPU), pinned ORFS image (OpenSTA), no cloud cost. Reproduce: `bash eda/vdd/run_sweep.sh <dir with
6_final.v/.sdc/.spef> <tag> [vcd]` (pins SkyWater commit ac7fb61f and the ORFS image digest); logs in `eda/vdd/logs/`.

## Why and what was missing
All sky130 results so far are at 1.80 V. Mining silicon runs far below its nominal voltage because dynamic energy ∝ C·V².
ORFS ships only the `tt_025C_1v80` Liberty file. SkyWater publishes the other `sky130_fd_sc_hd` corners only as JSON
(`google/skywater-pdk-libs-sky130_fd_sc_hd`, `timing/` + `cells/`). **There is no low-voltage tt corner**, only
ss_n40C at 1.28 / 1.35 / 1.40 / 1.44 / 1.60 / 1.76 V and ff corners (1.60 V exists only as a `_ccsnoise` file and is
not swept). A clean voltage sweep is therefore possible
**within one corner (ss, −40 °C)**; moving it to tt is not (no data; the Ar-Ge masası literature search of 2026-12-01
found no measured tt low-VDD sky130 silicon data either).

## Method
1. `eda/vdd/json2lib.py` converts the JSON corner into a `.lib` (428 cells).
   **Validation:** the converted tt_025C_1v80 gives the same results as the ORFS `.lib` on the ARGE-M5 netlist:
   - WNS −5.966 ns;
   - vectorless power 0.150 W at 0.1 activity, same split;
   - traced power **0.332 W**, which equals ARGE-M5.

   A first version wrote two-argument groups wrongly (`ff("IQ,IQ_N")` instead of `ff(IQ, IQ_N)`). Vectorless power still
   matched, but reading the VCD crashed. It was found and fixed before any traced number was recorded. All numbers in this
   report come from the fixed libraries; libraries rebuilt by `run_sweep.sh` from the pinned commit give the same WNS.
2. `eda/vdd/sta_corner.tcl`: OpenSTA with the corner `.lib`, the flow SDC, propagated clock and the extracted SPEF.
   Activity is either the ARGE-M5 zero-delay gate-level VCD, regenerated here (316/316 outputs correct, genesis nonce
   seen), or vectorless 0.1. Gate-level result lines: `eda/vdd/logs/gate_sim_results.txt`.
3. Achieved period = 18 ns − WNS. Energy per hash = power at the 18 ns SDC clock × 18 ns (ADR-009 Report A). This is
   the frequency-independent energy per cycle, since leakage is < 0.01 %. Throughput and density use the achieved period.

## Results — RPS=4 (ARGE-M5 netlist), traced
| Corner | Achieved period | fmax | Traced power @ 18 ns¹ | Energy / hash | vs ss 1.76 V | Density (MH/s/mm²) |
|---|---|---|---|---|---|---|
| tt 1.80 V (ORFS lib) | 23.97 ns | 41.73 MHz | 0.332 W | 5.98 nJ | | 18.18 |
| ss_n40C 1.76 V | 39.68 ns | 25.20 MHz | 0.314 W | 5.65 nJ | 0 | 10.98 |
| ss_n40C 1.44 V | 89.33 ns | 11.19 MHz | 0.197 W | 3.55 nJ | −37.3 % | 4.88 |
| ss_n40C 1.40 V | 104.10 ns | 9.61 MHz | 0.181 W | 3.26 nJ | −42.4 % | 4.19 |
| ss_n40C 1.35 V | 130.13 ns | 7.68 MHz | 0.165 W | 2.97 nJ | −47.5 % | 3.35 |
| ss_n40C 1.28 V | 191.72 ns | 5.22 MHz | 0.148 W | **2.66 nJ** | **−52.9 %** | 2.27 |

¹ The power column is the power if the core were clocked at 18 ns; it is used only to form energy per cycle. The real
operating power is that energy × fmax, e.g. ≈ 13.9 mW at 1.28 V (191.7 ns).

Traced split (seq / comb / clock) moves from 24 / 60 / 16 % (1.76 V) to 20 / 64 / 16 % (1.28 V).
The vectorless-0.1 sweep of the same netlist gives −57.5 % (1.76 → 1.28 V). Traced activity is the headline (ADR-009).

## RPS=2 vs RPS=4 under voltage scaling (traced, both netlists)
RPS=2 uses the ARGE-M3 netlist with its own zero-delay VCD (9 ns clock, regenerated here: 286/286 outputs correct);
RPS=4 uses the ARGE-M5 netlist and VCD (18 ns).
| | tt 1.80 V | ss 1.76 V | 1.44 V | 1.40 V | 1.35 V | 1.28 V |
|---|---|---|---|---|---|---|
| RPS=2: energy/hash (nJ), density (MH/s/mm²) | 7.94, 29.0 | 7.51, 17.5 | 4.63, 7.74 | 4.23, 6.63 | 3.86, 5.31 | 3.43, 3.60 |
| RPS=4: energy/hash (nJ), density (MH/s/mm²) | 5.98, 18.2 | 5.65, 11.0 | 3.55, 4.88 | 3.26, 4.19 | 2.97, 3.35 | 2.66, 2.27 |

- The tt traced RPS=2 value equals ARGE-M3 (7.94 nJ), which checks the method on the second design.
- Voltage gain 1.76 → 1.28 V (traced): RPS=2 −54.3 %, RPS=4 −52.9 %.
- **RPS=4 at 1.40 V (3.26 nJ, 4.19) dominates RPS=2 at 1.28 V (3.43 nJ, 3.60)**, on traced data: −5 % energy and
  +16 % density. The auditor's estimate from vectorless data predicted a tie; the traced run decides it narrowly.
- RPS=4 at 1.76 V (5.65, 11.0) against RPS=2 at 1.44 V (4.63, 7.74): +22 % energy for +42 % density, so the curves cross
  between these points. RPS=4 is better at the low-energy end; RPS=2 stays Pareto-optimal at the high-density end.
- The ARGE-M3 tt WNS from this STA is −3.31 ns, against −3.55 ns in its flow report; the M5 WNS matches exactly. It is
  the same netlist (vectorless 0.483 W equals `eda/trace-power/logs/sta_trace_pnr_t9.log`), and both curves use the same
  STA script, so the comparison is internally consistent. The gap to the flow report is unexplained: RPS=2 periods carry ±2 %.

## What this means
- **Voltage is the largest single energy reduction measured in this project, but it is not a like-for-like lever**:
  −53 % energy per hash for 1.76 → 1.28 V within ss_n40C (traced, C), paid for with ×4.8 lower density. The
  architecture steps were measured at about equal clock tightness: RPS=2 → RPS=4 −25 % (traced, PNR:sky130) and
  AsicBoost N=4 −13 % (flow power, PNR:asap7). Voltage and architecture stack: RPS=4 at 1.28 V (2.66 nJ) is the
  **lowest sky130** energy point we have. asap7 points (0.197–0.220 nJ, virtual node) are a different process and not
  compared.
- The price is throughput: ×4.8 slower from 1.76 to 1.28 V (same ss basis as the −53 %), or ×8.0 against tt 1.80 V
  (where the energy reduction is −55.5 %). For the same hash rate you need about that factor more silicon. This is the
  ADR-009 trade-off made explicit: energy ↓, density ↓. The energy target (< 7.5 nJ) was already met at tt; the
  density target (> 45 MH/s/mm²) moves further away.
- The ss corner is pessimistic for speed (slow process, −40 °C); a tt chip at 1.28 V would be faster than 5.2 MHz.
  **How much is unknown (no tt low-voltage library, no silicon data)**, so no tt low-voltage number is claimed.
- **Electrical limits at low voltage (disclosed, audit F5)**: at 1.28 V the tt-sized netlist has 12,022 max-slew and
  3,178 max-cap violations (RPS=4). The worst slew is 34.5 ns against the 5 ns table limit, ×6.9 beyond the
  characterised range. At tt the counts are 457 / 113, from the auditor's run (`eda/vdd/logs/audit_*`). RPS=2 at 1.28 V
  has 9,713 / 2,700 (this run's counter). The counts are not comparable across corners: the SkyWater max-transition limit differs per
  corner (1.5 / 5 / 10 / 10 / 5 ns from 1.76 V down to 1.28 V), so only the per-corner value is quoted. Where STA extrapolates beyond the tables, the 1.28 V numbers are less
  accurate; a slew-repaired run is needed before the low-voltage figures are used as design targets.
- **Hold (measured by the auditor)**: register-to-register hold is met at 1.28 V (worst +0.60 ns). The input-port hold
  of −6.37 ns is an artefact of the SDC boundary (input delay 1 ns), not a register path.
- Not modelled: re-sizing/re-synthesis for low voltage (would improve both axes), glitch power (zero-delay VCD), level
  shifters at the core boundary, and the minimum reliable VDD of the cells.

## Next
1. Same sweep for ARGE-M6/M7 (AsicBoost) netlists when they finish (no cloud cost).
2. A full PNR run with the ss_n40C 1.40 V library as the *target* library (sizing for low voltage). This is a cloud job:
   it needs the converted `.lib` as a custom ORFS platform library, about 4–5 h on ccx33, ≈ 1 €.

## LATCH-1 (first step, library analysis, class D)
Cell data, sky130_fd_sc_hd tt:
- `dlxtp_1` latch vs `dfxtp_1` flip-flop: area 15.01 vs 20.02 µm² (−25 %), clock-pin internal energy −33 % at tt and
  −21 % at ss_n40C 1.28 V (auditor, from the JSON cells); clock-pin capacitance about the same (1.75 vs 1.79 fF).
- Applied to RPS=4 (seq 24 %, clock 16 %, 20,328 FFs, about 0.41 mm² of FF area), as a derived class-D bound before the
  pulse generator and hold fixes: at most ≈ −8 % energy at tt (≈ −5 % at 1.28 V) and ≈ +5 % density. The Ar-Ge masası (Perplexity/Gemini, 2026-12-01) found no
  published total-design figure and expects hold-fix buffers to erode the cell gain.
- Decision: latch conversion is parked behind voltage and AsicBoost. It is reopened only if a PNR slice with hold repair
  shows ≥ 5 % energy.

Reproduce:
```
git clone --filter=blob:none --no-checkout https://github.com/google/skywater-pdk-libs-sky130_fd_sc_hd.git hd
(cd hd && git sparse-checkout set --no-cone /timing/sky130_fd_sc_hd__common.lib.json \
   /timing/sky130_fd_sc_hd__ss_n40C_1v28.lib.json '/cells/*/*__ss_n40C_1v28.lib.json' && git checkout)
python3 eda/vdd/json2lib.py hd ss_n40C_1v28 ss_n40C_1v28.lib
# STA: docker ORFS image, env LIB NET SDC SPEF [VCD SCOPE=tb_gate/dut/u], openroad -exit eda/vdd/sta_corner.tcl
```
