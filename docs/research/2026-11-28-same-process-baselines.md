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

---
## Verification against primary sources (2026-11-28, Claude read the sources)
Read in full or in the relevant sections: Taylor 2017 (IEEE Computer, PDF), Michigan EECS570 report (PDF), LDFranck README,
CDragon123-code README, Intel patent US20180004242A1 (Google Patents text), TICA CICC 2022 (2-page PDF, par.nsf.gov).
Not reachable from here: LDFranck MDPI article (HTTP 403), gmlewis/asic-reticulum (403), IEEE Xplore full texts
(VLSI 2019, ISSCC 2022 — paywalled).

### Confirmed / corrected
1. **ASICMiner Block Erupter (130 nm silicon)** — CONFIRMED: "hashes at 330 MH/s at 1.05 V and 2.5 W, reaching 392 MH/s at
   1.15 V. The ASIC performs one hash per cycle" (Taylor 2017, p. 63-64). So ≈ 330 MHz clock, one double-SHA-256 per clock
   (same architecture class as our Miner Core). 2.5 W is the figure given for the USB stick product; die area not given.
   7.58 nJ/hash = 2.5 W / 330 MH/s (derived). Other 130/110 nm data in the same article: Avalon 110 nm TSMC, one double
   SHA-256 pipeline, die 4 × 4 mm (no per-chip hash rate stated there).
2. **Michigan EECS570 — CORRECTION**: NOT an unrolled Bitcoin miner. "Pipeline" = one round per clock with a 3-stage
   intra-round pipeline, 66 cycles × 3.10 ns = 204.6 ns per 512-bit block; 0.416 mm² per hash element; Synopsys DC,
   IBM 130 nm lec25dscc25_TT, synthesis only (wire-load, no clock tree). Their "GHash/s" counts single 512-bit
   compressions. Per Bitcoin hash (2 compressions with midstate, derived): ≈ 2.4 MH/s per element, ≈ 5.9 MH/s/mm²,
   ≈ 35.9 nJ/hash (from 17.95 nJ per compression). Class report, not peer-reviewed.
3. **LDFranck SHA-256 (sky130, OpenLANE GDSII)** — CONFIRMED area 104,585 µm², fmax 97.89 MHz; iterative general-purpose
   core; cycles/block not in the README (article unreachable) → hash rate not derivable yet.
4. **CDragon123-code SHA-256 (sky130A, OpenROAD, 10 signoff checks)** — CONFIRMED: 66.7 MHz, core area 56,437 µm²,
   total power 20.3 mW, 64-round counter (one round per clock). Derived, assuming 64 cycles per block and 2 blocks per
   Bitcoin hash: ≈ 0.52 MH/s, ≈ 9.2 MH/s/mm², ≈ 39 nJ/hash (power figure's activity assumption unknown).
5. **Intel 3-phase latch patent US20180004242A1** (Suresh, Satpathy, Mathew; Google Patents status: Abandoned —
   not a legal conclusion) — CORRECTION of the "50 % lower clock power" summary. The patent text says: latches in each
   round are enabled once every 1.5 T, "reducing the throughput by about 33 %"; "switching capacitance in the sequential
   logic decreases by about 50 % ... performance per watt, as a whole, improves about 33 %". Also: shift-register
   flip-flop chains create up to 672 min-delay paths per round needing hold buffers; non-overlapping 3-phase latches
   remove them. So: J/hash better, hash/s per area WORSE in that scheme (unless the cycle is shortened by time borrowing).
6. **TICA (CICC 2022, Univ. / NSF-funded, 0.3 V)** — fully unrolled 64-stage SHA-256 datapath with 3-phase latches,
   49,152 latches (= 64 × 768 bits, one latch stage per round). CORRECTION to HANDOFF: the measured 19.3 % energy saving
   (17 dies) comes from timing-slack inference + adaptive clocking vs a baseline margined for 10 % VDD drop, NOT from
   latches vs flip-flops.
7. **Intel Bonanza Mine ISSCC 2022** — IEEE Xplore document number is 9731547 (search result), not 9757566 as Perplexity
   gave. Full text not read.

### Same-PDK comparison that is actually fair-ish (both sky130, both post-layout)
| | Bitcoin hashes/s per mm² | nJ per Bitcoin hash | basis |
|---|---|---|---|
| CDragon123 sky130 SHA-256 core | ≈ 9.2 M (derived) | ≈ 39 (derived) | OpenROAD signoff, 66.7 MHz |
| SAVRAN Miner Core RPS=1 | 38.3 M | ≈ 11.0 | PNR:sky130, 147.4 MHz |
| SAVRAN Miner Core RPS=2 | 29.6 M | ≈ 8.0 | PNR:sky130, 82.2 MHz |
Caveats: different architectures (general iterative core vs unrolled miner), unknown power-activity assumptions on their
side, our runs have open DRC/timing issues (see PNR docs). Orientation only; no superiority claim.
