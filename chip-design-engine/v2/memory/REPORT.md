# SAVRAN engine v2: ML-KEM forward-NTT search report

Generated 2026-12-23 18:25 UTC from `memory/designs/*.jsonl` (158 records). Every design below was chosen by the engine (lanes, bank map, schedules, pipeline, styles, reducer) inside generator templates written by Claude; no design was written by hand, and novelty against the literature is not claimed (memory-based in-place NTTs with conflict-free bank maps are a known class). Correctness: each EVALUATED design matched the FIPS 203 golden NTT on all 256 coefficients of 10 vectors in Icarus simulation (a test, not a proof) and its SIM cycles equalled the static model; the reduction and add/sub RTL is checked exhaustively with Verilator. Labels: cycles = SIM; delay/kGE = SYNTH:sky130 (Yosys+ABC, no placement); latency ns = SIM cycles x SYNTH:sky130 delay; LUT/FF/DSP = SYNTH:xc7-yosys (not Vivado, no P&R, fmax not measured). Coefficient storage (256x12 bit) is excluded from logic, as in BRAM-based papers; papers without BRAM include storage in their LUTs.

**Headline:** best engine design by LUT x cycles is `79b23e22`: 917 SIM cycles, 346 LUT / 86 FF / 3 DSP (SYNTH:xc7-yosys) = **1.284x** the market leader itabashi22-dsd (274 LUT x 902 cycles, 1 DSP, FNTT+INTT, Vivado P&R). Gate M1 (ratio <= 1 and DSP not higher): **not reached**. Not same-condition (tool, function, fmax): research class C.

## Outcomes

| status | count |
|---|---|
| EVALUATED | 147 |
| FILTERED_SURROGATE | 10 |
| EVAL_ERROR | 1 |

## Operators (learned by UCB1 from these outcomes)

| operator | tries | mean reward | entered the front |
|---|---|---|---|
| crossover | 2 | 1.00 | 2 |
| hazard | 7 | 0.86 | 6 |
| sparsify | 28 | 0.60 | 16 |
| style | 18 | 0.55 | 9 |
| routing | 3 | 0.53 | 1 |
| schedule | 26 | 0.52 | 12 |
| reduction | 12 | 0.52 | 5 |
| random | 12 | 0.50 | 6 |
| bankmap | 18 | 0.46 | 7 |
| gap | 13 | 0.40 | 4 |
| invent_reduction | 10 | 0.29 | 2 |
| pipeline | 8 | 0.16 | 1 |
| lanes | 1 | 0.00 | 0 |

Surrogate (least squares on log objectives): median |relative error| 0.04 over 396 predictions.

## Pareto front (latency, logic kGE, xc7 LUT)

| sig | P | W | xbar | carry | twiddles | reduction | pipe | cycles (SIM) | delay ps (SYNTH:sky130) | latency ns (cycles x delay) | kGE | LUT | FF | DSP | LUT x cycles vs market leader |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0d3cb8f4 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11579 | 1366 | 47.5 | 6839 | 437 | 24 | 3.265 |
| 3013d785 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11580 | 1366 | 47.4 | 6832 | 437 | 24 | 3.262 |
| 69f903b7 | 8 | 4 | andor | 0 | case | mont16 | 110 | 119 | 11647 | 1386 | 46.7 | 6991 | 437 | 24 | 3.366 |
| 3420ca34 | 8 | 4 | andor | 0 | case | mont16 | 110 | 119 | 11652 | 1387 | 47.0 | 6825 | 437 | 24 | 3.286 |
| 9778242f | 4 | 1 | andor | 0 | case | barrett24 | 110 | 230 | 7202 | 1656 | 24.8 | 2158 | 262 | 12 | 2.008 |
| 169ba267 | 4 | 1 | andor | 0 | case | barrett24 | 110 | 230 | 7248 | 1667 | 24.7 | 2044 | 275 | 12 | 1.902 |
| 9a4e4344 | 4 | 1 | andor | 0 | case | barrett24 | 110 | 230 | 7284 | 1675 | 24.7 | 2248 | 252 | 12 | 2.092 |
| 41bc91cc | 4 | 1 | andor | 0 | case | barrett24 | 110 | 230 | 7357 | 1692 | 24.4 | 2168 | 249 | 12 | 2.018 |
| 51341fa9 | 4 | 1 | andor | 1 | case | mont16 | 110 | 233 | 7565 | 1763 | 23.6 | 2171 | 296 | 12 | 2.047 |
| 4207f516 | 4 | 1 | andor | 1 | case | mont16 | 110 | 231 | 7672 | 1772 | 23.7 | 2163 | 296 | 12 | 2.022 |
| 2c2067cf | 4 | 1 | andor | 1 | case | mont16 | 110 | 232 | 7656 | 1776 | 23.5 | 2448 | 296 | 12 | 2.298 |
| 8a169a27 | 4 | 1 | andor | 0 | case | barrett24 | 110 | 245 | 7265 | 1780 | 24.6 | 2130 | 262 | 12 | 2.111 |
| 1e46adde | 4 | 1 | andor | 1 | case | mont16 | 110 | 230 | 7780 | 1789 | 23.5 | 2435 | 296 | 12 | 2.266 |
| 05cd56a9 | 4 | 1 | andor | 0 | case | mont16 | 110 | 230 | 7961 | 1831 | 22.6 | 2356 | 242 | 12 | 2.193 |
| 42a32f69 | 4 | 2 | andor | 0 | case | barrett24 | 110 | 230 | 7974 | 1834 | 24.4 | 1979 | 262 | 12 | 1.842 |
| d7484ecf | 4 | 1 | andor | 0 | case | mont16 | 110 | 233 | 7890 | 1838 | 22.6 | 2291 | 245 | 12 | 2.16 |
| baf7cf2f | 4 | 2 | andor | 1 | case | mont16 | 110 | 230 | 8720 | 2006 | 23.0 | 2024 | 296 | 12 | 1.884 |
| 08357622 | 4 | 1 | andor | 0 | case | fold-0006 | 110 | 245 | 9572 | 2345 | 20.8 | 2403 | 254 | 12 | 2.382 |
| 463f64b8 | 2 | 2 | andor | 1 | table | barrett24 | 110 | 454 | 6827 | 3100 | 12.2 | 820 | 152 | 6 | 1.506 |
| 614667e6 | 2 | 2 | andor | 1 | table | barrett24 | 110 | 454 | 6908 | 3136 | 12.0 | 799 | 152 | 6 | 1.468 |
| 363b7f49 | 2 | 2 | andor | 1 | table | barrett24 | 110 | 454 | 6921 | 3142 | 12.2 | 793 | 152 | 6 | 1.457 |
| 1801dd3e | 2 | 2 | andor | 1 | table | barrett24 | 110 | 454 | 6935 | 3148 | 12.2 | 787 | 152 | 6 | 1.446 |
| ad8fc0ee | 2 | 2 | andor | 1 | table | barrett24 | 110 | 454 | 6988 | 3173 | 11.8 | 756 | 152 | 6 | 1.389 |
| f416b2e1 | 2 | 2 | andor | 1 | table | barrett24 | 110 | 454 | 6988 | 3173 | 12.0 | 752 | 152 | 6 | 1.381 |
| 59e29ae8 | 2 | 2 | andor | 1 | table | mont16 | 110 | 454 | 7260 | 3296 | 11.1 | 789 | 152 | 6 | 1.449 |
| ae537587 | 2 | 2 | andor | 1 | table | mont16 | 110 | 454 | 7285 | 3307 | 11.0 | 758 | 152 | 6 | 1.392 |
| 3aab35be | 2 | 2 | andor | 1 | table | mont16 | 110 | 454 | 7329 | 3328 | 11.1 | 739 | 152 | 6 | 1.358 |
| 9ac255be | 2 | 2 | andor | 0 | table | mont16 | 110 | 469 | 7578 | 3554 | 10.8 | 808 | 143 | 6 | 1.533 |
| 112c36f5 | 1 | 1 | mux | 1 | table | barrett24 | 110 | 917 | 6852 | 6283 | 6.7 | 387 | 86 | 3 | 1.436 |
| a6333f3f | 1 | 1 | mux | 1 | table | mont16 | 110 | 917 | 7051 | 6466 | 6.2 | 367 | 86 | 3 | 1.362 |
| 79b23e22 | 1 | 1 | mux | 1 | table | mont16 | 110 | 917 | 7148 | 6555 | 6.2 | 346 | 86 | 3 | 1.284 |

## Market race (published FPGA NTT designs, see workloads/ntt_mlkem/market.json)

Market leader on LUT x cycles: **itabashi22-dsd** (Itabashi et al. (IEEE DSD 2022), 274 LUT x 902 cycles, 1 DSP, FNTT+INTT).

cycle-ATP = LUT x cycles (frequency not included: our fmax on FPGA is not measured). A ratio < 1 means fewer LUT-cycles than the competitor. Last column: engine designs no worse on every axis the paper reports (cycles, LUT, FF, DSP) and better on one. **Indicative only, not a market win:** Yosys synthesis vs Vivado P&R, fmax and BRAM not compared; rows whose design paper is not identified are not counted.

| competitor | function | their LUT/FF/DSP/cycles | our best cycle-ATP ratio (design) | engine designs no worse on reported axes (indicative) |
|---|---|---|---|---|
| yaman21-4bu | FNTT+INTT (does more: not same function) | 2543/792/4/232 | 0.538 (79b23e22) | none |
| yaman21-16bu | FNTT+INTT (does more: not same function) | 9508/2684/None/69 | 0.484 (79b23e22) | none |
| zhang21-iscas | FNTT+INTT (does more: not same function) | 609/640/2/490 | 1.063 (79b23e22) | none |
| sonbul25-ref25 | FNTT | 2128/1144/8/922 | 0.162 (79b23e22) | not counted (design paper not identified) |
| sonbul25-ref27 | FNTT | 2018/1829/None/1154 | 0.136 (79b23e22) | not counted (design paper not identified) |
| sonbul25-ref23-64bu | FNTT | 18296/12134/None/85 | 0.204 (79b23e22) | not counted (design paper not identified) |
| sonbul25-this | FNTT+INTT (does more: not same function) | 6841/6982/0/898 | 0.052 (79b23e22) | none |
| pqshield-ashes24 | FNTT ML-KEM+ML-DSA unified (does more: not same function) | 3821/2970/20/254 | 0.327 (79b23e22) | a05d0fba, fca26e67, feae564e, e1685230, 553a1568 |
| nguyen22 | FNTT+INTT (does more: not same function) | 1401/2929/4/446 | 0.508 (79b23e22) | none |
| ye22-tcas2 | FNTT+INTT (does more: not same function) | 1362/1036/7/556 | 0.419 (79b23e22) | 9ebbfa5d, 4357501d, 614667e6, 363b7f49, 8c39526f |
| bishehniasar21-arith | FNTT+INTT (does more: not same function) | 801/717/4/324 | 1.223 (79b23e22) | none |
| itabashi22-dsd | FNTT+INTT (does more: not same function) | 274/181/1/902 | 1.284 (79b23e22) | none |
| sun24 | FNTT+INTT (does more: not same function) | 1070/1071/5/306 | 0.969 (79b23e22) | none |
| javeed25-tcas2 | FNTT+INTT (does more: not same function) | 676/633/0/2016 | 0.233 (79b23e22) | none |
| waris25-c | FNTT+INTT (does more: not same function) | 1703/948/0/270 | 0.69 (79b23e22) | none |

## Reduction circuits in the library (recipe and emitted RTL exhaustively checked)

| name | origin | steps | RTL check | kGE | delay ps | LUT | DSP |
|---|---|---|---|---|---|---|---|
| barrett24 | known: Barrett, k=24, mu=5039 (as in Cal | 2 | pass | 2.453 | 6805.06 | 29 | 2 |
| mont16 | known: Montgomery, R=2^16 | 2 | pass | 1.881 | 7110.5 | 14 | 2 |
| fold-0002 | engine-invented: random fold sequence +  | 7 | pass | 1.667 | 12118.75 | 127 | 2 |
| fold-0003 | engine-invented: random fold sequence +  | 3 | pass | 2.336 | 8124.83 | 44 | 3 |
| fold-0004 | engine-invented: random fold sequence +  | 3 | pass | 3.155 | 8063.36 | 35 | 2 |
| fold-0005 | engine-invented: random fold sequence +  | 3 | pass | 2.376 | 8723.28 | 62 | 3 |
| fold-0006 | engine-invented: random fold sequence +  | 5 | pass | 1.374 | 9507.92 | 97 | 2 |
| fold-0007 | engine-invented: random fold sequence +  | 3 | pass | 3.112 | 9172.59 | 53 | 3 |
| fold-0008 | engine-invented: random fold sequence +  | 8 | pass | 1.746 | 13989.02 | 180 | 2 |
| fold-0009 | engine-invented: random fold sequence +  | 11 | pass | 1.737 | 17445.05 | 256 | 1 |
| fold-0010 | engine-invented: random fold sequence +  | 3 | pass | 3.364 | 10433.37 | 38 | 3 |
| fold-0011 | engine-invented: random fold sequence +  | 7 | pass | 1.607 | 12795.5 | 122 | 2 |
| fold-0012 | engine-invented: random fold sequence +  | 3 | pass | 2.414 | 8451.15 | 29 | 3 |
| fold-0013 | engine-invented: random fold sequence +  | 3 | pass | 3.56 | 9467.49 | 57 | 3 |
