# EXP-0011 — Miner Core rounds-per-stage (RPS) sweep: flip-flops vs energy vs density

> **Superseded energy figures (2026-11-28):** the vectorless-0.25 energy savings below (-40 / -53 / -60 %) are optimistic.
> Traced activity gives -31 / -43 / -50 % (ARGE-M2, ARGE-M4: `2026-11-28-arge-m2-traced-power.md`, `2026-11-28-arge-m4-rps34-traced-power.md`).

Label: **SYNTH:sky130** (sky130_fd_sc_hd tt_025C_1v80, Yosys 0.33 + ABC `-D 5000`; power: OpenSTA vectorless,
no wires, ideal clock). Correctness: RPS=1,2,3,4 **FUNCTIONAL** (`tests/run_miner_tests.py --rps N`: random jobs,
genesis nonce, start=winning nonce, II=1 + wrap, job protocol). RPS=4 simulated 2026-11-28: 1,830 outputs, 0 mismatches,
genesis nonce 2083236893 found; RPS=2 and RPS=4 now run in CI.
Silicon: no. PNR: only RPS=1 (EXP-0010).

| RPS | Flip-flops | Cell area | fmax (ABC) | Hashes/s/mm² | Energy/hash (act 0.25) | vs RPS=1 |
|---|---|---|---|---|---|---|
| 1 | 78,595 | 2.789 mm² | 200.7 MHz | 72.0 M | 4.55 nJ | — |
| 2 | 39,747 | 2.029 mm² | 121.6 MHz | 59.9 M | 2.75 nJ | density -17%, energy **-40%** |
| 3 | 26,789 | 1.762 mm² | 85.5 MHz | 48.5 M | 2.15 nJ | density -33%, energy -53% |
| 4 | 20,328 | 1.625 mm² | 60.7 MHz | 37.4 M | 1.84 nJ | density -48%, energy -60% |

Energy/hash = vectorless power at a 5 ns clock × 5 ns (one nonce per clock; dynamic energy per cycle is ~period-independent).
At activity 0.1 / 0.5 the RPS=2 saving is -45% / -34%.

## Reading
- Energy per hash falls fast with fewer stages because flip-flop + clock energy dominates (EXP-0009, confirmed by PNR EXP-0010: 71%).
- Density (hashes/s/mm²) falls more slowly than energy: RPS=2 trades 17% density for 40% less energy per hash.
- Mining cost = chip area (one-time) + electricity (per hash, forever), so RPS=2 is the first candidate for a "low J/TH" variant;
  RPS=1 stays the "max density" variant. A lower clock also leaves timing slack for lower voltage (not modelled: sky130 libs stop at 1.28 V).

## Limits / next
- Synthesis numbers were ~2× optimistic on power and 33% on fmax vs PNR for RPS=1 (EXP-0010). Next: PNR of RPS=2 to confirm.
- RPS=4 simulation test passed (2026-11-28). Not yet audited (independent-auditor).
- RPS=2 PNR plan: `docs/plans/EXP-0012-rps2-pnr-plan.md`.

Reproduce: `bash sha256-virtual-asic/synth/power/rps_sweep.sh "1 2 3 4" 5000` (each RPS ~15–25 min on 2 CPUs).
