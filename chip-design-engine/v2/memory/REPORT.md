# SAVRAN engine v2: ML-KEM forward-NTT search report

Generated 2026-12-24 12:30 UTC from `memory/designs/*.jsonl` (1983 records). Every design below was chosen by the engine (lanes, bank map, schedules, pipeline, styles, reducer) inside generator templates written by Claude; no design was written by hand, and novelty against the literature is not claimed (memory-based in-place NTTs with conflict-free bank maps are a known class). Correctness: each EVALUATED design matched the FIPS 203 golden NTT on all 256 coefficients of 10 vectors in Icarus simulation (a test, not a proof) and its SIM cycles equalled the static model; the reduction and add/sub RTL is checked exhaustively with Verilator. Labels: cycles = SIM; delay/kGE = SYNTH:sky130 (Yosys+ABC, no placement); latency ns = SIM cycles x SYNTH:sky130 delay; LUT/FF/DSP = SYNTH:xc7-yosys (not Vivado, no P&R, fmax not measured). Coefficient storage (256x12 bit) is excluded from logic, as in BRAM-based papers; papers without BRAM include storage in their LUTs.

**Headline:** best engine design by LUT x cycles is `2b64c958`: 917 SIM cycles, 297 LUT / 74 FF / 3 DSP (SYNTH:xc7-yosys) = **1.102x** the market leader itabashi22-dsd (274 LUT x 902 cycles, 1 DSP, FNTT+INTT, Vivado P&R). Gate M1 (ratio <= 1 and DSP not higher): **not reached**. Not same-condition (tool, function, fmax): research class C.

## Outcomes

| status | count |
|---|---|
| EVALUATED | 1874 |
| FILTERED_SURROGATE | 108 |
| EVAL_ERROR | 1 |

## Operators (learned by UCB1 from these outcomes)

| operator | tries | mean reward | entered the front |
|---|---|---|---|
| crossover | 82 | 0.58 | 33 |
| hazard | 76 | 0.51 | 31 |
| sparsify | 386 | 0.44 | 126 |
| schedule | 758 | 0.42 | 239 |
| bankmap | 147 | 0.40 | 45 |
| gap | 92 | 0.39 | 25 |
| routing | 28 | 0.36 | 7 |
| style | 116 | 0.32 | 28 |
| reduction | 111 | 0.30 | 21 |
| lanes | 16 | 0.16 | 1 |
| pipeline | 45 | 0.15 | 4 |
| invent_reduction | 41 | 0.15 | 3 |
| random | 85 | 0.08 | 7 |

Surrogate (least squares on log objectives): median |relative error| 0.04 over 5577 predictions.

## Pareto front (latency, logic kGE, xc7 LUT)

| sig | P | W | xbar | carry | twiddles | reduction | pipe | cycles (SIM) | delay ps (SYNTH:sky130) | latency ns (cycles x delay) | kGE | LUT | FF | DSP | LUT x cycles vs market leader |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 653c7d72 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11080 | 1285 | 46.6 | 6876 | 437 | 24 | 3.227 |
| be0aa422 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11343 | 1316 | 46.7 | 6287 | 437 | 24 | 2.951 |
| 074f6e57 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11471 | 1319 | 46.8 | 6263 | 437 | 24 | 2.914 |
| f677abc5 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 118 | 11395 | 1345 | 44.4 | 7399 | 527 | 24 | 3.533 |
| ad862b9f | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 120 | 11280 | 1354 | 44.2 | 6892 | 545 | 24 | 3.346 |
| b2f9794f | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 119 | 11381 | 1354 | 44.1 | 7462 | 545 | 24 | 3.593 |
| 1b89e912 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 119 | 11386 | 1355 | 44.1 | 6927 | 527 | 24 | 3.335 |
| 3de1aa26 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11710 | 1358 | 46.5 | 6316 | 437 | 24 | 2.964 |
| 2c9c58c2 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11733 | 1361 | 47.8 | 6162 | 437 | 24 | 2.892 |
| 03aa9fc3 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11789 | 1368 | 47.1 | 6168 | 437 | 24 | 2.895 |
| be35a4e2 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11601 | 1369 | 46.6 | 6105 | 437 | 24 | 2.915 |
| 3db9d891 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11860 | 1376 | 46.4 | 6856 | 437 | 24 | 3.218 |
| 54275be8 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 120 | 11465 | 1376 | 43.9 | 6789 | 491 | 24 | 3.296 |
| 55e31194 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11708 | 1382 | 46.5 | 6064 | 437 | 24 | 2.895 |
| 7bf6df94 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11708 | 1382 | 46.5 | 6219 | 437 | 24 | 2.969 |
| d2525ab2 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11772 | 1389 | 46.4 | 6065 | 437 | 24 | 2.896 |
| b5ed749d | 8 | 4 | andor | 0 | case | mont16 | 110 | 120 | 11666 | 1400 | 46.9 | 6013 | 437 | 24 | 2.92 |
| 0beaaf83 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 120 | 11830 | 1420 | 44.3 | 6557 | 527 | 24 | 3.184 |
| 16eefe5b | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 12476 | 1472 | 46.7 | 6042 | 437 | 24 | 2.885 |
| 74e7bf6b | 8 | 4 | andor | 1 | case | barrett24 | 110 | 118 | 13102 | 1546 | 51.0 | 5980 | 712 | 24 | 2.855 |
| e433026a | 8 | 4 | andor | 1 | case | fold-0006 | 110 | 118 | 13195 | 1557 | 42.9 | 6531 | 716 | 24 | 3.118 |
| b0ea257f | 8 | 4 | andor | 0 | case | mont16 | 110 | 133 | 11708 | 1557 | 46.3 | 6210 | 437 | 24 | 3.342 |
| ffc5a4e5 | 8 | 4 | andor | 1 | case | mont16 | 110 | 118 | 13380 | 1579 | 47.2 | 5773 | 608 | 24 | 2.756 |
| a7abfe8a | 8 | 4 | andor | 1 | case | mont16 | 110 | 118 | 13556 | 1600 | 47.2 | 5889 | 608 | 24 | 2.812 |
| b194479f | 4 | 1 | andor | 0 | case | barrett24 | 110 | 229 | 7009 | 1605 | 24.8 | 2799 | 287 | 12 | 2.593 |
| 2c85e792 | 4 | 1 | andor | 0 | case | barrett24 | 110 | 229 | 7130 | 1633 | 24.7 | 2135 | 268 | 12 | 1.978 |
| b2675818 | 4 | 1 | andor | 0 | case | barrett24 | 110 | 233 | 7058 | 1644 | 24.6 | 2329 | 278 | 12 | 2.196 |
| d1b9168c | 4 | 1 | andor | 0 | case | barrett24 | 110 | 230 | 7159 | 1646 | 24.8 | 2106 | 262 | 12 | 1.96 |
| 0f601f6c | 4 | 2 | andor | 0 | table | barrett24 | 110 | 227 | 7340 | 1666 | 24.3 | 1808 | 262 | 12 | 1.661 |
| ceabbcbd | 4 | 1 | andor | 0 | case | mont16 | 110 | 229 | 7292 | 1670 | 22.3 | 3091 | 248 | 12 | 2.864 |
| 4d468d93 | 4 | 1 | andor | 0 | case | mont16 | 110 | 229 | 7332 | 1679 | 22.6 | 2491 | 245 | 12 | 2.308 |
| 62911f04 | 4 | 2 | andor | 0 | table | barrett24 | 110 | 228 | 7366 | 1680 | 24.1 | 1954 | 249 | 12 | 1.803 |
| d032cb23 | 4 | 1 | andor | 0 | case | mont16 | 110 | 229 | 7345 | 1682 | 22.1 | 2554 | 245 | 12 | 2.366 |
| fad0c816 | 4 | 1 | andor | 0 | case | mont16 | 110 | 230 | 7321 | 1684 | 22.7 | 2017 | 236 | 12 | 1.877 |
| b30ca5b2 | 4 | 1 | andor | 0 | case | mont16 | 110 | 229 | 7367 | 1687 | 22.3 | 2518 | 245 | 12 | 2.333 |
| 7e56fdb5 | 4 | 1 | andor | 0 | case | mont16 | 110 | 229 | 7387 | 1692 | 22.3 | 2506 | 245 | 12 | 2.322 |
| 49480171 | 4 | 2 | andor | 0 | table | barrett24 | 110 | 228 | 7420 | 1692 | 24.1 | 1791 | 275 | 12 | 1.652 |
| 1d3d1bcf | 4 | 1 | andor | 0 | case | mont16 | 110 | 230 | 7360 | 1693 | 22.7 | 2007 | 236 | 12 | 1.868 |
| ba3fcb25 | 4 | 2 | andor | 0 | table | barrett24 | 110 | 228 | 7428 | 1694 | 23.9 | 1834 | 275 | 12 | 1.692 |
| 42f37507 | 4 | 1 | andor | 0 | case | mont16 | 110 | 229 | 7427 | 1701 | 22.3 | 2469 | 245 | 12 | 2.288 |

## Market race (published FPGA NTT designs, see workloads/ntt_mlkem/market.json)

Market leader on LUT x cycles: **itabashi22-dsd** (Itabashi et al. (IEEE DSD 2022), 274 LUT x 902 cycles, 1 DSP, FNTT+INTT).

cycle-ATP = LUT x cycles (frequency not included: our fmax on FPGA is not measured). A ratio < 1 means fewer LUT-cycles than the competitor. Last column: engine designs no worse on every axis the paper reports (cycles, LUT, FF, DSP) and better on one. **Indicative only, not a market win:** Yosys synthesis vs Vivado P&R, fmax and BRAM not compared; rows whose design paper is not identified are not counted.

| competitor | function | their LUT/FF/DSP/cycles | our best cycle-ATP ratio (design) | engine designs no worse on reported axes (indicative) |
|---|---|---|---|---|
| yaman21-4bu | FNTT+INTT (does more: not same function) | 2543/792/4/232 | 0.462 (2b64c958) | none |
| yaman21-16bu | FNTT+INTT (does more: not same function) | 9508/2684/None/69 | 0.415 (2b64c958) | none |
| zhang21-iscas | FNTT+INTT (does more: not same function) | 609/640/2/490 | 0.913 (2b64c958) | none |
| sonbul25-ref25 | FNTT | 2128/1144/8/922 | 0.139 (2b64c958) | not counted (design paper not identified) |
| sonbul25-ref27 | FNTT | 2018/1829/None/1154 | 0.117 (2b64c958) | not counted (design paper not identified) |
| sonbul25-ref23-64bu | FNTT | 18296/12134/None/85 | 0.175 (2b64c958) | not counted (design paper not identified) |
| sonbul25-this | FNTT+INTT (does more: not same function) | 6841/6982/0/898 | 0.044 (2b64c958) | none |
| pqshield-ashes24 | FNTT ML-KEM+ML-DSA unified (does more: not same function) | 3821/2970/20/254 | 0.281 (2b64c958) | a05d0fba, fca26e67, feae564e, e1685230, 553a1568 |
| nguyen22 | FNTT+INTT (does more: not same function) | 1401/2929/4/446 | 0.436 (2b64c958) | none |
| ye22-tcas2 | FNTT+INTT (does more: not same function) | 1362/1036/7/556 | 0.36 (2b64c958) | 9ebbfa5d, 4357501d, 614667e6, 363b7f49, 8c39526f |
| bishehniasar21-arith | FNTT+INTT (does more: not same function) | 801/717/4/324 | 1.049 (2b64c958) | none |
| itabashi22-dsd | FNTT+INTT (does more: not same function) | 274/181/1/902 | 1.102 (2b64c958) | none |
| sun24 | FNTT+INTT (does more: not same function) | 1070/1071/5/306 | 0.832 (2b64c958) | none |
| javeed25-tcas2 | FNTT+INTT (does more: not same function) | 676/633/0/2016 | 0.2 (2b64c958) | none |
| waris25-c | FNTT+INTT (does more: not same function) | 1703/948/0/270 | 0.592 (2b64c958) | none |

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
| fold-0014 | engine-invented: random fold sequence +  | 11 | pass | 2.107 | 18136.46 | 209 | 2 |
| fold-0015 | engine-invented: random fold sequence +  | 9 | pass | 1.975 | 14805.11 | 153 | 1 |
| fold-0016 | engine-invented: random fold sequence +  | 3 | pass | 2.838 | 8841.72 | 29 | 3 |
| fold-0017 | engine-invented: random fold sequence +  | 11 | pass | 2.431 | 19272.73 | 240 | 1 |
| fold-0018 | engine-invented: random fold sequence +  | 13 | pass | 1.951 | 20489.57 | 316 | 0 |
| fold-0019 | engine-invented: random fold sequence +  | 6 | pass | 1.681 | 10374.14 | 136 | 2 |
| fold-0020 | engine-invented: random fold sequence +  | 12 | pass | 2.585 | 19643.22 | 279 | 1 |
| fold-0021 | engine-invented: random fold sequence +  | 5 | pass | 1.786 | 11522.19 | 108 | 4 |
| fold-0022 | engine-invented: random fold sequence +  | 10 | pass | 1.808 | 17108.55 | 211 | 1 |
| fold-0023 | engine-invented: random fold sequence +  | 3 | pass | 2.533 | 9443.28 | 62 | 3 |
| fold-0024 | engine-invented: random fold sequence +  | 5 | pass | 2.163 | 12671.98 | 100 | 5 |
| fold-0025 | engine-invented: random fold sequence +  | 12 | pass | 2.233 | 19418.64 | 281 | 1 |
| fold-0026 | engine-invented: random fold sequence +  | 5 | pass | 3.104 | 14162.42 | 84 | 5 |
| fold-0027 | engine-invented: random fold sequence +  | 3 | pass | 4.5 | 8721.97 | 50 | 2 |
| fold-0028 | engine-invented: random fold sequence +  | 8 | pass | 1.727 | 15008.2 | 180 | 1 |
| fold-0029 | engine-invented: random fold sequence +  | 3 | pass | 2.118 | 7638.89 | 26 | 3 |
| fold-0030 | engine-invented: random fold sequence +  | 10 | pass | 1.817 | 16693.2 | 222 | 2 |
| fold-0031 | engine-invented: random fold sequence +  | 3 | pass | 3.317 | 8654.21 | 26 | 3 |
| fold-0032 | engine-invented: random fold sequence +  | 8 | pass | 1.698 | 13327.86 | 147 | 1 |
| fold-0033 | engine-invented: random fold sequence +  | 8 | pass | 1.966 | 14640.27 | 166 | 2 |
| fold-0034 | engine-invented: random fold sequence +  | 3 | pass | 2.487 | 8460.41 | 56 | 3 |
| fold-0035 | engine-invented: random fold sequence +  | 5 | pass | 3.646 | 13639.91 | 95 | 4 |
| fold-0036 | engine-invented: random fold sequence +  | 3 | pass | 3.527 | 10009.45 | 26 | 3 |
| fold-0037 | engine-invented: random fold sequence +  | 4 | pass | 3.079 | 10959.74 | 81 | 4 |
| fold-0038 | engine-invented: random fold sequence +  | 10 | pass | 1.785 | 15790.97 | 211 | 2 |
| fold-0039 | engine-invented: random fold sequence +  | 6 | pass | 1.791 | 10811.22 | 102 | 2 |
| fold-0040 | engine-invented: random fold sequence +  | 7 | pass | 1.869 | 13792.62 | 97 | 2 |
| fold-0041 | engine-invented: random fold sequence +  | 3 | pass | 2.816 | 8201.72 | 29 | 3 |
| fold-0042 | engine-invented: random fold sequence +  | 7 | pass | 1.918 | 13723.8 | 143 | 2 |
| fold-0043 | engine-invented: random fold sequence +  | 3 | pass | 3.905 | 9772.09 | 26 | 3 |
| fold-0044 | engine-invented: random fold sequence +  | 14 | pass | 1.937 | 20514.36 | 297 | 0 |
