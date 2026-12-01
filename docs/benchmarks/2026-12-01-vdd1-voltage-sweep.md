# VDD-1: supply-voltage sweep of the placed RPS=4 Miner Core (and RPS=2), traced power

Date: 2026-12-01. Label: **PNR:sky130, re-timed at other library corners** — the netlist, SPEF and clock tree are the
ARGE-M5 (RPS=4, `pnr-results-sha256d_miner_rps4_t18`) and ARGE-M3 (RPS=2, `pnr-results-sha256d_miner_rps2_t9`) results,
placed and sized for tt 1.80 V. They are not re-optimised for each voltage. Evidence class **C** (simulation/STA).
Runs: local workspace (4 vCPU), pinned ORFS image (OpenSTA), no cloud cost.

## Why and what was missing
All sky130 results so far are at 1.80 V. Mining silicon runs far below its nominal voltage because dynamic energy ∝ C·V².
ORFS ships only the `tt_025C_1v80` Liberty file. SkyWater publishes the other `sky130_fd_sc_hd` corners only as JSON
(`google/skywater-pdk-libs-sky130_fd_sc_hd`, `timing/` + `cells/`). **There is no low-voltage tt corner**, only
ss_n40C at 1.28 / 1.35 / 1.40 / 1.44 / 1.60 / 1.76 V and ff corners. A clean voltage sweep is therefore possible
**within one corner (ss, −40 °C)**; moving it to tt is not (no data; the Ar-Ge masası literature search of 2026-12-01
found no measured tt low-VDD sky130 silicon data either).

## Method
1. `eda/vdd/json2lib.py` converts the JSON corner into a `.lib` (428 cells).
   **Validation:** the converted tt_025C_1v80 gives the same results as the ORFS `.lib` on the ARGE-M5 netlist:
   - WNS −5.966 ns;
   - vectorless power 0.150 W at 0.1 activity, same split;
   - traced power **0.332 W**, which equals ARGE-M5.

   A first version wrote two-argument groups wrongly (`ff("IQ,IQ_N")` instead of `ff(IQ, IQ_N)`). Vectorless power still
   matched, but reading the VCD crashed. It was found and fixed before any traced number was recorded.
2. `eda/vdd/sta_corner.tcl`: OpenSTA with the corner `.lib`, the flow SDC, propagated clock and the extracted SPEF.
   Activity is either the ARGE-M5 zero-delay gate-level VCD, regenerated here (316/316 outputs correct, genesis nonce
   seen), or vectorless 0.1.
3. Achieved period = 18 ns − WNS. Energy per hash = power at the 18 ns SDC clock × 18 ns (ADR-009 Report A). This is
   the frequency-independent energy per cycle, since leakage is < 0.01 %. Throughput and density use the achieved period.

## Results — RPS=4 (ARGE-M5 netlist), traced
| Corner | Achieved period | fmax | Traced power @ 18 ns | Energy / hash | vs ss 1.76 V | Density (MH/s/mm²) |
|---|---|---|---|---|---|---|
| tt 1.80 V (ORFS lib) | 23.97 ns | 41.73 MHz | 0.332 W | 5.98 nJ | | 18.18 |
| ss_n40C 1.76 V | 39.68 ns | 25.20 MHz | 0.314 W | 5.65 nJ | 0 | 10.98 |
| ss_n40C 1.44 V | 89.33 ns | 11.19 MHz | 0.197 W | 3.55 nJ | −37.3 % | 4.88 |
| ss_n40C 1.40 V | 104.10 ns | 9.61 MHz | 0.181 W | 3.26 nJ | −42.4 % | 4.19 |
| ss_n40C 1.35 V | 130.13 ns | 7.68 MHz | 0.165 W | 2.97 nJ | −47.5 % | 3.35 |
| ss_n40C 1.28 V | 191.72 ns | 5.22 MHz | 0.148 W | **2.66 nJ** | **−52.9 %** | 2.27 |

Traced split (seq / comb / clock) moves from 24 / 60 / 16 % (1.76 V) to 20 / 64 / 16 % (1.28 V).
The vectorless-0.1 sweep of the same netlist gives −57.5 % (1.76 → 1.28 V). Traced activity is the headline (ADR-009).

## RPS=2 vs RPS=4 under voltage scaling (vectorless 0.1, both netlists)
| | 1.76 V | 1.44 V | 1.40 V | 1.35 V | 1.28 V |
|---|---|---|---|---|---|
| RPS=2: energy/cycle, density | 4.10 nJ, 17.5 | 2.41 nJ, 7.74 | 2.15 nJ, 6.63 | 1.92 nJ, 5.31 | 1.67 nJ, 3.60 |
| RPS=4: energy/cycle, density | 2.54 nJ, 11.0 | 1.52 nJ, 4.88 | 1.37 nJ, 4.19 | 1.23 nJ, 3.35 | 1.08 nJ, 2.27 |
Energy/cycle is shown at 0.1 activity, so only ratios are meaningful; density is in MH/s/mm².

- RPS=2 voltage gain 1.76 → 1.28 V: −59.2 %; RPS=4: −57.5 % (same method).
- **RPS=4 at 1.40 V (1.37 nJ, 4.19) dominates RPS=2 at 1.28 V (1.67 nJ, 3.60)**: better on both axes. RPS=4 at 1.76 V
  (2.54, 11.0) against RPS=2 at 1.44 V (2.41, 7.74): +5 % energy for +42 % density, so the two curves cross there.
  RPS=4 wins at low energy, and RPS=2 stays Pareto-optimal only at the high-density end (tt / 1.76 V).
- The ARGE-M3 tt WNS from this STA is −3.31 ns, vs −3.55 ns in its flow report; the M5 one matches exactly. This
  difference is not explained (it is the reference netlist, not the converted library), so RPS=2 periods carry ±2 %.

## What this means
- **Voltage is the biggest energy lever measured in this project**: −53 % energy per hash for 1.76 → 1.28 V within ss_n40C
  (traced, C). The architecture steps so far were RPS=2 → RPS=4 −25 % (traced, PNR:sky130) and AsicBoost N=4 −13 %
  (flow power, PNR:asap7). Voltage and architecture stack: RPS=4 at low voltage is the lowest-energy point we have.
- The price is throughput: ×7.3 slower at 1.28 V. For the same hash rate you need ≈ ×7 more silicon. This is the
  ADR-009 trade-off made explicit: energy ↓, density ↓. The energy target (< 7.5 nJ) was already met at tt; the
  density target (> 45 MH/s/mm²) moves further away.
- The ss corner is pessimistic for speed (slow process, −40 °C); a tt chip at 1.28 V would be faster than 5.2 MHz.
  **How much is unknown (no tt low-voltage library, no silicon data)**, so no tt low-voltage number is claimed.
- Not modelled: re-sizing/re-synthesis for low voltage (would improve both axes), hold timing at low voltage, glitch
  power (zero-delay VCD), level shifters at the core boundary, and the minimum reliable VDD of the cells.

## Next
1. Same sweep for ARGE-M6/M7 (AsicBoost) netlists when they finish (no cloud cost).
2. A full PNR run with the ss_n40C 1.40 V library as the *target* library (sizing for low voltage). This is a cloud job:
   it needs the converted `.lib` as a custom ORFS platform library, about 4–5 h on ccx33, ≈ 1 €.

## LATCH-1 (first step, library analysis, class D)
Cell data, sky130_fd_sc_hd tt:
- `dlxtp_1` latch vs `dfxtp_1` flip-flop: area 15.01 vs 20.02 µm² (−25 %), clock-pin internal energy −33 %, clock-pin
  capacitance about the same (1.75 vs 1.79 fF).
- Applied to RPS=4 (seq 24 %, clock 16 %, 20,328 FFs, about 0.41 mm² of FF area): at most ≈ −8 % energy and ≈ +5 %
  density, before the pulse generator and hold fixes. The Ar-Ge masası (Perplexity/Gemini, 2026-12-01) found no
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
