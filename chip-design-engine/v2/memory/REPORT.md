# SAVRAN engine v2: ML-KEM forward-NTT search report

Generated 2026-12-27 12:22 UTC from `memory/designs/*.jsonl` (4922 records). Every design below was chosen by the engine (lanes, bank map, schedules, pipeline, styles, reducer) inside generator templates written by Claude; no design was written by hand, and novelty against the literature is not claimed (memory-based in-place NTTs with conflict-free bank maps are a known class). Correctness: each EVALUATED design matched the FIPS 203 golden NTT on all 256 coefficients of 10 vectors in Icarus simulation (a test, not a proof) and its SIM cycles equalled the static model; the reduction and add/sub RTL is checked exhaustively with Verilator. Labels: cycles = SIM; delay/kGE = SYNTH:sky130 (Yosys+ABC, no placement); latency ns = SIM cycles x SYNTH:sky130 delay; LUT/FF/DSP = SYNTH:xc7-yosys (not Vivado, no P&R, fmax not measured). Coefficient storage (256x12 bit) is excluded from logic, as in BRAM-based papers; papers without BRAM include storage in their LUTs.

**Headline:** best engine design by LUT x cycles is `eb450a09`: 901 SIM cycles, 292 LUT / 95 FF / 3 DSP (SYNTH:xc7-yosys) = **1.065x** the market leader itabashi22-dsd (274 LUT x 902 cycles, 1 DSP, FNTT+INTT, Vivado P&R). Gate M1 (ratio <= 1 and DSP not higher): **not reached**. Not same-condition (tool, function, fmax): research class C.

## Outcomes

| status | count |
|---|---|
| EVALUATED | 4655 |
| FILTERED_SURROGATE | 266 |
| EVAL_ERROR | 1 |

## Operators (learned by UCB1 from these outcomes)

| operator | tries | mean reward | entered the front |
|---|---|---|---|
| crossover | 373 | 0.44 | 74 |
| hazard | 278 | 0.41 | 75 |
| sparsify | 1136 | 0.39 | 309 |
| schedule | 1451 | 0.39 | 399 |
| gap | 342 | 0.35 | 68 |
| bankmap | 453 | 0.34 | 111 |
| routing | 93 | 0.30 | 15 |
| style | 183 | 0.27 | 33 |
| reduction | 153 | 0.25 | 21 |
| lanes | 87 | 0.23 | 1 |
| pipeline | 64 | 0.14 | 5 |
| invent_reduction | 58 | 0.13 | 3 |
| random | 251 | 0.03 | 7 |

Surrogate (least squares on log objectives): median |relative error| 0.04 over 13920 predictions.

## Pareto front (latency, logic kGE, xc7 LUT)

| sig | P | W | xbar | carry | twiddles | reduction | pipe | cycles (SIM) | delay ps (SYNTH:sky130) | latency ns (cycles x delay) | kGE | LUT | FF | DSP | LUT x cycles vs market leader |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1e55ea0a | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11017 | 1267 | 48.0 | 6333 | 437 | 24 | 2.947 |
| 83a691b3 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11092 | 1276 | 47.9 | 6295 | 437 | 24 | 2.929 |
| 8563b3de | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11207 | 1278 | 46.2 | 6853 | 237 | 24 | 3.161 |
| 046ab8b7 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 116 | 11148 | 1293 | 44.0 | 7504 | 527 | 24 | 3.522 |
| e0394251 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11273 | 1296 | 47.3 | 6326 | 437 | 24 | 2.944 |
| 2d5748c5 | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11482 | 1309 | 46.2 | 6329 | 237 | 24 | 2.919 |
| be0aa422 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11343 | 1316 | 46.7 | 6287 | 437 | 24 | 2.951 |
| ba0105cf | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11448 | 1316 | 46.7 | 6327 | 437 | 24 | 2.944 |
| 074f6e57 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11471 | 1319 | 46.8 | 6263 | 437 | 24 | 2.914 |
| e6cd2092 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11504 | 1323 | 47.0 | 6163 | 437 | 24 | 2.868 |
| c8205777 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 116 | 11408 | 1323 | 44.1 | 6865 | 527 | 24 | 3.222 |
| 294eefc6 | 8 | 4 | andor | 0 | case | mont16 | 110 | 117 | 11404 | 1334 | 46.6 | 6124 | 437 | 24 | 2.899 |
| f038dd45 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 116 | 11540 | 1339 | 44.0 | 6906 | 527 | 24 | 3.241 |
| f64b9aaf | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11546 | 1339 | 47.8 | 6065 | 437 | 24 | 2.847 |
| 410545cd | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11383 | 1343 | 46.5 | 6297 | 437 | 24 | 3.006 |
| 22777914 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 117 | 11514 | 1347 | 44.1 | 6609 | 473 | 24 | 3.129 |
| e91e13a5 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11660 | 1352 | 46.4 | 6192 | 437 | 24 | 2.906 |
| 457ff3c3 | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11660 | 1352 | 46.4 | 6175 | 437 | 24 | 2.898 |
| ac5dfe38 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11783 | 1355 | 47.6 | 6078 | 437 | 24 | 2.828 |
| c27c7b27 | 8 | 4 | andor | 0 | case | mont16 | 110 | 117 | 11634 | 1361 | 46.5 | 6103 | 437 | 24 | 2.889 |
| 3dd6396d | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 117 | 11671 | 1366 | 43.5 | 6886 | 509 | 24 | 3.26 |
| 0e31df35 | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 12004 | 1368 | 46.3 | 6253 | 237 | 24 | 2.884 |
| e72e4dd2 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 119 | 11513 | 1370 | 43.0 | 6870 | 527 | 24 | 3.308 |
| 54275be8 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 120 | 11465 | 1376 | 43.9 | 6789 | 491 | 24 | 3.296 |
| 36625af4 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11663 | 1376 | 46.4 | 6012 | 437 | 24 | 2.87 |
| d2525ab2 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11772 | 1389 | 46.4 | 6065 | 437 | 24 | 2.896 |
| fe869e1a | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 12224 | 1394 | 46.0 | 6265 | 237 | 24 | 2.89 |
| 7d2012d2 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 118 | 11848 | 1398 | 43.9 | 6800 | 545 | 24 | 3.247 |
| 9b8ae733 | 8 | 4 | andor | 0 | case | barrett24 | 110 | 120 | 11739 | 1409 | 51.7 | 6002 | 489 | 24 | 2.914 |
| b017640b | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 118 | 11976 | 1413 | 44.4 | 6591 | 545 | 24 | 3.147 |
| 0beaaf83 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 120 | 11830 | 1420 | 44.3 | 6557 | 527 | 24 | 3.184 |
| 69c731db | 8 | 4 | andor | 0 | case | mont16 | 110 | 120 | 11863 | 1424 | 47.3 | 5914 | 437 | 24 | 2.871 |
| 2f194097 | 8 | 4 | andor | 0 | case | mont16 | 110 | 120 | 11890 | 1427 | 46.9 | 5995 | 437 | 24 | 2.911 |
| c91b884a | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 118 | 12245 | 1445 | 43.9 | 6792 | 563 | 24 | 3.243 |
| 5b2f6155 | 8 | 4 | andor | 1 | case | mont16 | 110 | 119 | 12194 | 1451 | 46.9 | 5858 | 584 | 24 | 2.821 |
| 096205ed | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 118 | 12455 | 1470 | 44.0 | 6640 | 505 | 24 | 3.17 |
| 39b0cdd4 | 8 | 4 | andor | 1 | case | mont16 | 110 | 117 | 12637 | 1479 | 46.7 | 5714 | 560 | 24 | 2.705 |
| 65bd9f7f | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 117 | 12815 | 1499 | 43.9 | 6696 | 509 | 24 | 3.17 |
| 11919864 | 8 | 4 | andor | 0 | case | mont16 | 110 | 124 | 12229 | 1516 | 46.7 | 3992 | 431 | 24 | 2.003 |
| f32db8c2 | 8 | 4 | andor | 0 | case | mont16 | 110 | 124 | 12406 | 1538 | 46.7 | 3744 | 428 | 24 | 1.878 |

## Market race (published FPGA NTT designs, see workloads/ntt_mlkem/market.json)

Market leader on LUT x cycles: **itabashi22-dsd** (Itabashi et al. (IEEE DSD 2022), 274 LUT x 902 cycles, 1 DSP, FNTT+INTT).

cycle-ATP = LUT x cycles (frequency not included: our fmax on FPGA is not measured). A ratio < 1 means fewer LUT-cycles than the competitor. Last column: engine designs no worse on every axis the paper reports (cycles, LUT, FF, DSP) and better on one. **Indicative only, not a market win:** Yosys synthesis vs Vivado P&R, fmax and BRAM not compared; rows whose design paper is not identified are not counted.

| competitor | function | their LUT/FF/DSP/cycles | our best cycle-ATP ratio (design) | engine designs no worse on reported axes (indicative) |
|---|---|---|---|---|
| yaman21-4bu | FNTT+INTT (does more: not same function) | 2543/792/4/232 | 0.446 (eb450a09) | none |
| yaman21-16bu | FNTT+INTT (does more: not same function) | 9508/2684/None/69 | 0.401 (eb450a09) | none |
| zhang21-iscas | FNTT+INTT (does more: not same function) | 609/640/2/490 | 0.882 (eb450a09) | none |
| sonbul25-ref25 | FNTT | 2128/1144/8/922 | 0.134 (eb450a09) | not counted (design paper not identified) |
| sonbul25-ref27 | FNTT | 2018/1829/None/1154 | 0.113 (eb450a09) | not counted (design paper not identified) |
| sonbul25-ref23-64bu | FNTT | 18296/12134/None/85 | 0.169 (eb450a09) | not counted (design paper not identified) |
| sonbul25-this | FNTT+INTT (does more: not same function) | 6841/6982/0/898 | 0.043 (22789905) | none |
| pqshield-ashes24 | FNTT ML-KEM+ML-DSA unified (does more: not same function) | 3821/2970/20/254 | 0.271 (eb450a09) | a05d0fba, fca26e67, feae564e, e1685230, 553a1568 |
| nguyen22 | FNTT+INTT (does more: not same function) | 1401/2929/4/446 | 0.421 (eb450a09) | none |
| ye22-tcas2 | FNTT+INTT (does more: not same function) | 1362/1036/7/556 | 0.347 (eb450a09) | 9ebbfa5d, 4357501d, 614667e6, 363b7f49, 8c39526f |
| bishehniasar21-arith | FNTT+INTT (does more: not same function) | 801/717/4/324 | 1.014 (eb450a09) | none |
| itabashi22-dsd | FNTT+INTT (does more: not same function) | 274/181/1/902 | 1.065 (eb450a09) | none |
| sun24 | FNTT+INTT (does more: not same function) | 1070/1071/5/306 | 0.804 (eb450a09) | none |
| javeed25-tcas2 | FNTT+INTT (does more: not same function) | 676/633/0/2016 | 0.193 (eb450a09) | none |
| waris25-c | FNTT+INTT (does more: not same function) | 1703/948/0/270 | 0.572 (eb450a09) | none |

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
| fold-0054 | engine-invented: random fold sequence +  | 10 | pass | 2.302 | 16341.66 | 184 | 1 |
| fold-0055 | engine-invented: random fold sequence +  | 3 | pass | 2.338 | 8221.0 | 62 | 3 |
| fold-0056 | engine-invented: random fold sequence +  | 12 | pass | 2.57 | 20080.36 | 263 | 1 |
| fold-0057 | engine-invented: random fold sequence +  | 3 | pass | 3.497 | 9139.91 | 53 | 3 |
| fold-0058 | engine-invented: random fold sequence +  | 4 | pass | 3.037 | 10607.45 | 78 | 4 |
| fold-0059 | engine-invented: random fold sequence +  | 4 | pass | 2.211 | 9595.0 | 82 | 4 |
| fold-0060 | engine-invented: random fold sequence +  | 4 | pass | 2.581 | 11061.86 | 81 | 3 |
| fold-0061 | engine-invented: random fold sequence +  | 8 | pass | 1.512 | 13228.64 | 175 | 1 |
