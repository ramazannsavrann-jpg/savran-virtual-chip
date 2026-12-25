# SAVRAN engine v2: ML-KEM forward-NTT search report

Generated 2026-12-25 12:45 UTC from `memory/designs/*.jsonl` (3270 records). Every design below was chosen by the engine (lanes, bank map, schedules, pipeline, styles, reducer) inside generator templates written by Claude; no design was written by hand, and novelty against the literature is not claimed (memory-based in-place NTTs with conflict-free bank maps are a known class). Correctness: each EVALUATED design matched the FIPS 203 golden NTT on all 256 coefficients of 10 vectors in Icarus simulation (a test, not a proof) and its SIM cycles equalled the static model; the reduction and add/sub RTL is checked exhaustively with Verilator. Labels: cycles = SIM; delay/kGE = SYNTH:sky130 (Yosys+ABC, no placement); latency ns = SIM cycles x SYNTH:sky130 delay; LUT/FF/DSP = SYNTH:xc7-yosys (not Vivado, no P&R, fmax not measured). Coefficient storage (256x12 bit) is excluded from logic, as in BRAM-based papers; papers without BRAM include storage in their LUTs.

**Headline:** best engine design by LUT x cycles is `b5323ff5`: 899 SIM cycles, 296 LUT / 74 FF / 3 DSP (SYNTH:xc7-yosys) = **1.077x** the market leader itabashi22-dsd (274 LUT x 902 cycles, 1 DSP, FNTT+INTT, Vivado P&R). Gate M1 (ratio <= 1 and DSP not higher): **not reached**. Not same-condition (tool, function, fmax): research class C.

## Outcomes

| status | count |
|---|---|
| EVALUATED | 3093 |
| FILTERED_SURROGATE | 176 |
| EVAL_ERROR | 1 |

## Operators (learned by UCB1 from these outcomes)

| operator | tries | mean reward | entered the front |
|---|---|---|---|
| crossover | 192 | 0.49 | 53 |
| hazard | 139 | 0.43 | 43 |
| sparsify | 667 | 0.41 | 197 |
| schedule | 1079 | 0.40 | 306 |
| gap | 211 | 0.39 | 53 |
| bankmap | 336 | 0.38 | 93 |
| routing | 43 | 0.30 | 8 |
| style | 156 | 0.29 | 31 |
| reduction | 140 | 0.27 | 21 |
| lanes | 41 | 0.21 | 1 |
| pipeline | 59 | 0.15 | 5 |
| invent_reduction | 50 | 0.14 | 3 |
| random | 157 | 0.04 | 7 |

Surrogate (least squares on log objectives): median |relative error| 0.04 over 9234 predictions.

## Pareto front (latency, logic kGE, xc7 LUT)

| sig | P | W | xbar | carry | twiddles | reduction | pipe | cycles (SIM) | delay ps (SYNTH:sky130) | latency ns (cycles x delay) | kGE | LUT | FF | DSP | LUT x cycles vs market leader |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 8563b3de | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11207 | 1278 | 46.2 | 6853 | 237 | 24 | 3.161 |
| 2d5748c5 | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11482 | 1309 | 46.2 | 6329 | 237 | 24 | 2.919 |
| be0aa422 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11343 | 1316 | 46.7 | 6287 | 437 | 24 | 2.951 |
| 074f6e57 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11471 | 1319 | 46.8 | 6263 | 437 | 24 | 2.914 |
| fa1187ad | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 116 | 11477 | 1331 | 44.3 | 6870 | 491 | 24 | 3.224 |
| f64b9aaf | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11546 | 1339 | 47.8 | 6065 | 437 | 24 | 2.847 |
| 410545cd | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11383 | 1343 | 46.5 | 6297 | 437 | 24 | 3.006 |
| f7d58b44 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 118 | 11398 | 1345 | 44.3 | 7007 | 509 | 24 | 3.345 |
| 22777914 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 117 | 11514 | 1347 | 44.1 | 6609 | 473 | 24 | 3.129 |
| 8085bf84 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11733 | 1349 | 47.4 | 6169 | 437 | 24 | 2.87 |
| e91e13a5 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11660 | 1352 | 46.4 | 6192 | 437 | 24 | 2.906 |
| 2c9c58c2 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11733 | 1361 | 47.8 | 6162 | 437 | 24 | 2.892 |
| 17accab7 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11733 | 1361 | 47.2 | 6172 | 437 | 24 | 2.897 |
| 03aa9fc3 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11789 | 1368 | 47.1 | 6168 | 437 | 24 | 2.895 |
| 0e31df35 | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 12004 | 1368 | 46.3 | 6253 | 237 | 24 | 2.884 |
| be35a4e2 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11601 | 1369 | 46.6 | 6105 | 437 | 24 | 2.915 |
| 54275be8 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 120 | 11465 | 1376 | 43.9 | 6789 | 491 | 24 | 3.296 |
| 55e31194 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11708 | 1382 | 46.5 | 6064 | 437 | 24 | 2.895 |
| d2525ab2 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11772 | 1389 | 46.4 | 6065 | 437 | 24 | 2.896 |
| b5ed749d | 8 | 4 | andor | 0 | case | mont16 | 110 | 120 | 11666 | 1400 | 46.9 | 6013 | 437 | 24 | 2.92 |
| 0beaaf83 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 120 | 11830 | 1420 | 44.3 | 6557 | 527 | 24 | 3.184 |
| 2f194097 | 8 | 4 | andor | 0 | case | mont16 | 110 | 120 | 11890 | 1427 | 46.9 | 5995 | 437 | 24 | 2.911 |
| de20393e | 8 | 4 | andor | 0 | case | mont16 | 110 | 120 | 11905 | 1429 | 47.4 | 5917 | 437 | 24 | 2.873 |
| 16eefe5b | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 12476 | 1472 | 46.7 | 6042 | 437 | 24 | 2.885 |
| 26cf26b5 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 133 | 11514 | 1531 | 44.0 | 6664 | 509 | 24 | 3.586 |
| c8d6d373 | 8 | 4 | andor | 1 | case | mont16 | 110 | 117 | 13130 | 1536 | 47.3 | 5822 | 608 | 24 | 2.756 |
| 4c9261ce | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 13098 | 1546 | 46.6 | 6001 | 433 | 24 | 2.865 |
| 74f83389 | 8 | 4 | andor | 1 | case | fold-0006 | 110 | 118 | 13111 | 1547 | 42.7 | 6486 | 728 | 24 | 3.097 |
| b0ea257f | 8 | 4 | andor | 0 | case | mont16 | 110 | 133 | 11708 | 1557 | 46.3 | 6210 | 437 | 24 | 3.342 |
| 05f98ad0 | 8 | 4 | andor | 1 | case | mont16 | 110 | 120 | 13062 | 1567 | 47.1 | 5845 | 608 | 24 | 2.838 |
| ffc5a4e5 | 8 | 4 | andor | 1 | case | mont16 | 110 | 118 | 13380 | 1579 | 47.2 | 5773 | 608 | 24 | 2.756 |
| 3873493a | 8 | 4 | andor | 1 | case | mont16 | 110 | 118 | 13428 | 1585 | 47.0 | 5787 | 608 | 24 | 2.763 |
| af741595 | 8 | 4 | andor | 1 | case | mont16 | 110 | 116 | 13670 | 1586 | 47.1 | 5730 | 584 | 24 | 2.689 |
| b194479f | 4 | 1 | andor | 0 | case | barrett24 | 110 | 229 | 7009 | 1605 | 24.8 | 2799 | 287 | 12 | 2.593 |
| 553e5d85 | 4 | 2 | andor | 0 | table | barrett24 | 110 | 228 | 7110 | 1621 | 24.4 | 1999 | 281 | 12 | 1.844 |
| 14960630 | 4 | 2 | andor | 0 | table | barrett24 | 110 | 229 | 7143 | 1636 | 24.1 | 2107 | 268 | 12 | 1.952 |
| baf17755 | 4 | 2 | andor | 0 | table | barrett24 | 110 | 227 | 7229 | 1641 | 23.9 | 2005 | 255 | 12 | 1.842 |
| f13b0642 | 4 | 1 | andor | 0 | case | mont16 | 110 | 229 | 7242 | 1658 | 22.4 | 2533 | 245 | 12 | 2.347 |
| 4960e379 | 4 | 2 | andor | 0 | table | barrett24 | 110 | 228 | 7292 | 1663 | 23.9 | 2003 | 268 | 12 | 1.848 |
| 0f601f6c | 4 | 2 | andor | 0 | table | barrett24 | 110 | 227 | 7340 | 1666 | 24.3 | 1808 | 262 | 12 | 1.661 |

## Market race (published FPGA NTT designs, see workloads/ntt_mlkem/market.json)

Market leader on LUT x cycles: **itabashi22-dsd** (Itabashi et al. (IEEE DSD 2022), 274 LUT x 902 cycles, 1 DSP, FNTT+INTT).

cycle-ATP = LUT x cycles (frequency not included: our fmax on FPGA is not measured). A ratio < 1 means fewer LUT-cycles than the competitor. Last column: engine designs no worse on every axis the paper reports (cycles, LUT, FF, DSP) and better on one. **Indicative only, not a market win:** Yosys synthesis vs Vivado P&R, fmax and BRAM not compared; rows whose design paper is not identified are not counted.

| competitor | function | their LUT/FF/DSP/cycles | our best cycle-ATP ratio (design) | engine designs no worse on reported axes (indicative) |
|---|---|---|---|---|
| yaman21-4bu | FNTT+INTT (does more: not same function) | 2543/792/4/232 | 0.451 (b5323ff5) | none |
| yaman21-16bu | FNTT+INTT (does more: not same function) | 9508/2684/None/69 | 0.406 (b5323ff5) | none |
| zhang21-iscas | FNTT+INTT (does more: not same function) | 609/640/2/490 | 0.892 (b5323ff5) | none |
| sonbul25-ref25 | FNTT | 2128/1144/8/922 | 0.136 (22789905) | not counted (design paper not identified) |
| sonbul25-ref27 | FNTT | 2018/1829/None/1154 | 0.114 (b5323ff5) | not counted (design paper not identified) |
| sonbul25-ref23-64bu | FNTT | 18296/12134/None/85 | 0.171 (b5323ff5) | not counted (design paper not identified) |
| sonbul25-this | FNTT+INTT (does more: not same function) | 6841/6982/0/898 | 0.043 (22789905) | none |
| pqshield-ashes24 | FNTT ML-KEM+ML-DSA unified (does more: not same function) | 3821/2970/20/254 | 0.274 (b5323ff5) | a05d0fba, fca26e67, feae564e, e1685230, 553a1568 |
| nguyen22 | FNTT+INTT (does more: not same function) | 1401/2929/4/446 | 0.426 (b5323ff5) | none |
| ye22-tcas2 | FNTT+INTT (does more: not same function) | 1362/1036/7/556 | 0.351 (b5323ff5) | 9ebbfa5d, 4357501d, 614667e6, 363b7f49, 8c39526f |
| bishehniasar21-arith | FNTT+INTT (does more: not same function) | 801/717/4/324 | 1.025 (b5323ff5) | none |
| itabashi22-dsd | FNTT+INTT (does more: not same function) | 274/181/1/902 | 1.077 (b5323ff5) | none |
| sun24 | FNTT+INTT (does more: not same function) | 1070/1071/5/306 | 0.813 (b5323ff5) | none |
| javeed25-tcas2 | FNTT+INTT (does more: not same function) | 676/633/0/2016 | 0.195 (b5323ff5) | none |
| waris25-c | FNTT+INTT (does more: not same function) | 1703/948/0/270 | 0.579 (b5323ff5) | none |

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
| fold-0045 | engine-invented: random fold sequence +  | 3 | pass | 2.414 | 8451.15 | 29 | 3 |
| fold-0046 | engine-invented: random fold sequence +  | 7 | pass | 2.16 | 14231.64 | 97 | 2 |
| fold-0047 | engine-invented: random fold sequence +  | 4 | pass | 2.253 | 9779.05 | 65 | 3 |
| fold-0048 | engine-invented: random fold sequence +  | 4 | pass | 3.603 | 12761.54 | 41 | 4 |
| fold-0049 | engine-invented: random fold sequence +  | 4 | pass | 3.939 | 12573.82 | 38 | 4 |
| fold-0050 | engine-invented: random fold sequence +  | 13 | pass | 2.002 | 19920.5 | 288 | 0 |
| fold-0051 | engine-invented: random fold sequence +  | 7 | pass | 1.582 | 11683.69 | 149 | 1 |
| fold-0052 | engine-invented: random fold sequence +  | 4 | pass | 2.419 | 10787.43 | 53 | 4 |
| fold-0053 | engine-invented: random fold sequence +  | 9 | pass | 1.743 | 15414.57 | 230 | 1 |
