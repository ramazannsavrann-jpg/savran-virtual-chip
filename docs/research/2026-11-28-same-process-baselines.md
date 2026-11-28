# Same-process (130 nm) baselines for "best J/TH and hash/s/mm² at the same process"

Source: Perplexity answers relayed by the founder on 2026-11-28 (links below). **Numbers are as reported by Perplexity and
not yet re-checked by us against the primary sources**, except where marked "derived". Use them as orientation, not as a
superiority baseline, until each primary source has been read.

## Reported 130 nm SHA-256 / Bitcoin designs

| Design | Process / level | Area | Clock | Hash rate | Energy/hash | Link |
|---|---|---|---|---|---|---|
| LDFranck SHA-256 | sky130, OpenLane GDSII, generic SHA-256 core (not a miner) | 0.1046 mm² | 97.89 MHz | not reported | not reported | https://github.com/LDFranck/SHA-256 , https://www.mdpi.com/2073-431X/13/1/9 |
| CDragon123-code SHA-256 | sky130A, OpenROAD GDSII, Caravel MPW, generic core | 0.0564 mm² | 66.7 MHz | not reported | not reported (20.3 mW total) | https://github.com/CDragon123-code/SHA-256 |
| gmlewis asic-reticulum | sky130 / Tiny Tapeout, SHA-256 hashcash pipeline with midstate | not reported | — | — | — | https://github.com/gmlewis/asic-reticulum |
| Michigan EECS570 "Pipeline" (class report) | IBM 130 nm, **synthesis only**, 512 hash elements | 215 mm² system; 0.416 mm²/HE | 3.10 ns/round × 66 | 2.50 GH/s (512 HE) | 17.95 nJ/hash (44.9 W) | https://zwtaoumich.github.io/paper/EECS570_Final_Report.pdf |
| ASICMiner USB stick | 130 nm **silicon**, 1.05 V | not reported | — | 330 MH/s @ 2.5 W | 7.58 nJ/hash (derived by Perplexity from power/rate) | http://parallel.ucsd.edu/papers/Taylor_Bitcoin_IEEE_Computer_2017.pdf |

Derived (by us, from the row above, unverified inputs): Michigan per hash element 2.50e9/512 = 4.88 MH/s on 0.416 mm²
→ ≈ 11.7 MH/s/mm² (synthesis-level).

## Where SAVRAN stands (our own numbers, our flow)
- Miner Core v1 RPS=1: 38.3 MH/s/mm² cell area, ≈ 11.0 nJ/hash (**PNR:sky130**, 1.8 V tt, ORFS default activity) — docs/benchmarks/2026-11-27-miner-core-v1-pnr.md
- RPS=2: 29.6 MH/s/mm², ≈ 8.03 nJ/hash (**PNR:sky130**) — docs/benchmarks/2026-11-28-miner-rps2-pnr.md

Reading (not a claim): our PNR numbers are better than the Michigan synthesis-level report on both axes and in the same
range as ASICMiner's 130 nm silicon energy (7.58 nJ at 1.05 V vs our 8.03 nJ at 1.8 V nominal). These are NOT
like-for-like: different process (IBM 130 / unknown 130 vs sky130), different level (synthesis / silicon vs PNR estimate),
different voltage and activity assumptions. No superiority claim until same workload + same correctness + reproducible
scripts (CLAUDE.md).
Gap: Perplexity found **no** sky130 Bitcoin SHA-256d miner publishing area + clock + hash rate + energy together.
("Not found" is not "does not exist".) A fully measured, reproducible open sky130 SHA-256d miner would be a useful
public baseline in itself.

## Latch-based pipelines (for EXP-LAT1)
- Intel: 3-phase non-overlapping latch clocking, one latch stage per SHA-256 round; reported **~50 % lower clock power**;
  in the 2019 VLSI engine latch clocking contributed ≈ 10 % energy efficiency among other optimisations; best result
  0.063 J/GHash at 250 mV, 14 nm. Non-overlapping phases avoid race-through and remove hold buffers; latches allow time borrowing.
  - Suresh et al., "A 250mV, 0.063 J/GHash Bitcoin Mining Engine in 14nm CMOS Featuring Dual-VCC SHA-256 Datapath and
    3-Phase Latch-Based Clocking", VLSI 2019, https://ieeexplore.ieee.org/document/8805442
  - Suresh et al., "Bonanza Mine: an Ultra-Low-Voltage Energy-Efficient Bitcoin Mining ASIC", ISSCC 2022, https://ieeexplore.ieee.org/document/9757566
  - Intel patent US20180004242A1, https://patents.google.com/patent/US20180004242A1/en
- Related: "Clock Design Methodology for Energy and Computation Efficient Bitcoin Mining Machines" (variation-aware CTS:
  -99 % hold violations, -12 % clock power, up to -64 % clock buffers), https://dl.acm.org/doi/abs/10.1145/3505170.3506720
- Our relevance (estimate, not measured): in our RPS=1 PNR, sequential 43 % + clock tree 28 % of power. Halving clock-tree
  power alone would be ≈ -14 % energy/hash; sky130 cannot model the ultra-low-voltage part of Intel's gain.
