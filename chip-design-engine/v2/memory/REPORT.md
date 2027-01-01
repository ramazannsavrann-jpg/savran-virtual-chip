# SAVRAN engine v2: ML-KEM forward-NTT search report

Generated 2027-01-01 13:32 UTC from `memory/designs/*.jsonl` (7027 records). Every design below was chosen by the engine (lanes, bank map, schedules, pipeline, styles, reducer) inside generator templates written by Claude; no design was written by hand, and novelty against the literature is not claimed (memory-based in-place NTTs with conflict-free bank maps are a known class). Correctness: each EVALUATED design matched the FIPS 203 golden NTT on all 256 coefficients of 10 vectors in Icarus simulation (a test, not a proof) and its SIM cycles equalled the static model; the reduction and add/sub RTL is checked exhaustively with Verilator. Labels: cycles = SIM; delay/kGE = SYNTH:sky130 (Yosys+ABC, no placement); latency ns = SIM cycles x SYNTH:sky130 delay; LUT/FF/DSP = SYNTH:xc7-yosys (not Vivado, no P&R, fmax not measured). Coefficient storage (256x12 bit) is excluded from logic, as in BRAM-based papers; papers without BRAM include storage in their LUTs.

**Headline:** best engine design by LUT x cycles is `92fc9d04`: 900 SIM cycles, 288 LUT / 74 FF / 3 DSP (SYNTH:xc7-yosys) = **1.049x** the market leader itabashi22-dsd (274 LUT x 902 cycles, 1 DSP, FNTT+INTT, Vivado P&R). Gate M1 (ratio <= 1 and DSP not higher): **not reached**. Not same-condition (tool, function, fmax): research class C.

## Outcomes

| status | count |
|---|---|
| EVALUATED | 6653 |
| FILTERED_SURROGATE | 373 |
| EVAL_ERROR | 1 |

## Operators (learned by UCB1 from these outcomes)

| operator | tries | mean reward | entered the front |
|---|---|---|---|
| crossover | 847 | 0.41 | 134 |
| schedule | 1906 | 0.38 | 491 |
| sparsify | 1463 | 0.37 | 357 |
| hazard | 533 | 0.37 | 112 |
| bankmap | 536 | 0.33 | 123 |
| gap | 474 | 0.32 | 83 |
| routing | 202 | 0.30 | 28 |
| style | 215 | 0.27 | 37 |
| lanes | 162 | 0.24 | 3 |
| reduction | 174 | 0.24 | 22 |
| pipeline | 69 | 0.13 | 5 |
| invent_reduction | 67 | 0.13 | 3 |
| random | 379 | 0.02 | 7 |

Surrogate (least squares on log objectives): median |relative error| 0.04 over 19914 predictions.

## Pareto front (latency, logic kGE, xc7 LUT)

| sig | P | W | xbar | carry | twiddles | reduction | pipe | cycles (SIM) | delay ps (SYNTH:sky130) | latency ns (cycles x delay) | kGE | LUT | FF | DSP | LUT x cycles vs market leader |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1e55ea0a | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11017 | 1267 | 48.0 | 6333 | 437 | 24 | 2.947 |
| 4dc0c0ee | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11017 | 1267 | 48.1 | 6182 | 437 | 24 | 2.877 |
| d8896f73 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11022 | 1268 | 47.8 | 6347 | 437 | 24 | 2.953 |
| 9a68468e | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11154 | 1272 | 46.0 | 6307 | 237 | 24 | 2.909 |
| 4ea0d9bc | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11187 | 1275 | 46.0 | 6841 | 237 | 24 | 3.155 |
| 83a691b3 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11092 | 1276 | 47.9 | 6295 | 437 | 24 | 2.929 |
| ea30c725 | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11208 | 1278 | 46.1 | 6264 | 237 | 24 | 2.889 |
| db7fb8ed | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11217 | 1279 | 45.9 | 6621 | 237 | 24 | 3.054 |
| 8f19233b | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 115 | 11146 | 1282 | 44.2 | 7549 | 545 | 24 | 3.513 |
| 046ab8b7 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 116 | 11148 | 1293 | 44.0 | 7504 | 527 | 24 | 3.522 |
| 6bdc1f32 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 115 | 11401 | 1311 | 44.3 | 6932 | 491 | 24 | 3.226 |
| 074f6e57 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11471 | 1319 | 46.8 | 6263 | 437 | 24 | 2.914 |
| 9f29d52c | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11476 | 1320 | 46.7 | 6081 | 437 | 24 | 2.83 |
| 96034baf | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 117 | 11288 | 1321 | 43.9 | 7545 | 491 | 24 | 3.572 |
| 30f64f10 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 117 | 11290 | 1321 | 44.1 | 7087 | 509 | 24 | 3.355 |
| 4e68adea | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 118 | 11212 | 1323 | 43.3 | 6875 | 527 | 24 | 3.282 |
| c8205777 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 116 | 11408 | 1323 | 44.1 | 6865 | 527 | 24 | 3.222 |
| fc6f479d | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11615 | 1324 | 46.0 | 6258 | 237 | 24 | 2.887 |
| b727750d | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11644 | 1327 | 46.3 | 6257 | 237 | 24 | 2.886 |
| 19161b44 | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11655 | 1329 | 46.7 | 6228 | 237 | 24 | 2.873 |
| f4e65c33 | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11700 | 1334 | 46.0 | 6241 | 237 | 24 | 2.879 |
| 294eefc6 | 8 | 4 | andor | 0 | case | mont16 | 110 | 117 | 11404 | 1334 | 46.6 | 6124 | 437 | 24 | 2.899 |
| e2c03187 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 115 | 11606 | 1335 | 44.3 | 6804 | 509 | 24 | 3.166 |
| fd41ad09 | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11746 | 1339 | 46.1 | 6137 | 237 | 24 | 2.831 |
| f64b9aaf | 8 | 4 | andor | 0 | case | mont16 | 110 | 116 | 11546 | 1339 | 47.8 | 6065 | 437 | 24 | 2.847 |
| a05cecfc | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 115 | 11648 | 1340 | 44.2 | 6697 | 527 | 24 | 3.116 |
| f5e51554 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 115 | 11654 | 1340 | 43.8 | 6817 | 563 | 24 | 3.172 |
| e9c86160 | 8 | 4 | andor | 0 | case | mont16 | 100 | 114 | 11772 | 1342 | 46.0 | 6305 | 237 | 24 | 2.908 |
| e90a9696 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11691 | 1344 | 46.5 | 6135 | 437 | 24 | 2.855 |
| 8afc58de | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 115 | 11698 | 1345 | 44.0 | 6779 | 491 | 24 | 3.154 |
| 22777914 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 117 | 11514 | 1347 | 44.1 | 6609 | 473 | 24 | 3.129 |
| 2a8c561a | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11715 | 1347 | 46.5 | 6130 | 437 | 24 | 2.852 |
| ac5dfe38 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11783 | 1355 | 47.6 | 6078 | 437 | 24 | 2.828 |
| c27c7b27 | 8 | 4 | andor | 0 | case | mont16 | 110 | 117 | 11634 | 1361 | 46.5 | 6103 | 437 | 24 | 2.889 |
| e72e4dd2 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 119 | 11513 | 1370 | 43.0 | 6870 | 527 | 24 | 3.308 |
| 54275be8 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 120 | 11465 | 1376 | 43.9 | 6789 | 491 | 24 | 3.296 |
| 1d554e97 | 8 | 4 | andor | 0 | case | mont16 | 110 | 115 | 11965 | 1376 | 46.6 | 6071 | 437 | 24 | 2.825 |
| 36625af4 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11663 | 1376 | 46.4 | 6012 | 437 | 24 | 2.87 |
| 8294b2a6 | 8 | 4 | andor | 0 | case | fold-0006 | 110 | 118 | 11740 | 1385 | 43.9 | 6693 | 523 | 24 | 3.196 |
| d2525ab2 | 8 | 4 | andor | 0 | case | mont16 | 110 | 118 | 11772 | 1389 | 46.4 | 6065 | 437 | 24 | 2.896 |

## Market race (published FPGA NTT designs, see workloads/ntt_mlkem/market.json)

Market leader on LUT x cycles: **itabashi22-dsd** (Itabashi et al. (IEEE DSD 2022), 274 LUT x 902 cycles, 1 DSP, FNTT+INTT).

cycle-ATP = LUT x cycles (frequency not included: our fmax on FPGA is not measured). A ratio < 1 means fewer LUT-cycles than the competitor. Last column: engine designs no worse on every axis the paper reports (cycles, LUT, FF, DSP) and better on one. **Indicative only, not a market win:** Yosys synthesis vs Vivado P&R, fmax and BRAM not compared; rows whose design paper is not identified are not counted.

| competitor | function | their LUT/FF/DSP/cycles | our best cycle-ATP ratio (design) | engine designs no worse on reported axes (indicative) |
|---|---|---|---|---|
| yaman21-4bu | FNTT+INTT (does more: not same function) | 2543/792/4/232 | 0.439 (92fc9d04) | none |
| yaman21-16bu | FNTT+INTT (does more: not same function) | 9508/2684/None/69 | 0.395 (92fc9d04) | none |
| zhang21-iscas | FNTT+INTT (does more: not same function) | 609/640/2/490 | 0.869 (92fc9d04) | none |
| sonbul25-ref25 | FNTT | 2128/1144/8/922 | 0.132 (92fc9d04) | not counted (design paper not identified) |
| sonbul25-ref27 | FNTT | 2018/1829/None/1154 | 0.111 (92fc9d04) | not counted (design paper not identified) |
| sonbul25-ref23-64bu | FNTT | 18296/12134/None/85 | 0.167 (92fc9d04) | not counted (design paper not identified) |
| sonbul25-this | FNTT+INTT (does more: not same function) | 6841/6982/0/898 | 0.042 (92fc9d04) | none |
| pqshield-ashes24 | FNTT ML-KEM+ML-DSA unified (does more: not same function) | 3821/2970/20/254 | 0.267 (92fc9d04) | a05d0fba, fca26e67, feae564e, e1685230, 553a1568 |
| nguyen22 | FNTT+INTT (does more: not same function) | 1401/2929/4/446 | 0.415 (92fc9d04) | none |
| ye22-tcas2 | FNTT+INTT (does more: not same function) | 1362/1036/7/556 | 0.342 (92fc9d04) | 9ebbfa5d, 4357501d, 614667e6, 363b7f49, 8c39526f |
| bishehniasar21-arith | FNTT+INTT (does more: not same function) | 801/717/4/324 | 0.999 (92fc9d04) | none |
| itabashi22-dsd | FNTT+INTT (does more: not same function) | 274/181/1/902 | 1.049 (92fc9d04) | none |
| sun24 | FNTT+INTT (does more: not same function) | 1070/1071/5/306 | 0.792 (92fc9d04) | none |
| javeed25-tcas2 | FNTT+INTT (does more: not same function) | 676/633/0/2016 | 0.19 (92fc9d04) | none |
| waris25-c | FNTT+INTT (does more: not same function) | 1703/948/0/270 | 0.564 (92fc9d04) | none |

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
| fold-0062 | engine-invented: random fold sequence +  | 5 | pass | 3.037 | 14317.06 | 64 | 5 |
| fold-0063 | engine-invented: random fold sequence +  | 4 | pass | 1.77 | 10071.26 | 86 | 4 |
| fold-0064 | engine-invented: random fold sequence +  | 5 | pass | 2.342 | 11806.19 | 107 | 5 |
| fold-0065 | engine-invented: random fold sequence +  | 4 | pass | 2.333 | 10956.25 | 53 | 4 |
| fold-0066 | engine-invented: random fold sequence +  | 3 | pass | 2.862 | 8249.84 | 41 | 3 |
| fold-0067 | engine-invented: random fold sequence +  | 4 | pass | 2.819 | 11175.59 | 38 | 4 |
| fold-0068 | engine-invented: random fold sequence +  | 4 | pass | 2.1 | 9849.0 | 54 | 4 |
| fold-0069 | engine-invented: random fold sequence +  | 3 | pass | 2.064 | 7965.81 | 60 | 3 |
| fold-0070 | engine-invented: random fold sequence +  | 5 | pass | 3.13 | 13278.49 | 94 | 5 |
