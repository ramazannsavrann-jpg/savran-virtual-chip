# EXP-0008: first OpenROAD place-and-route (PNR:sky130) — round style comparison on a 4-stage slice

Flow: OpenROAD-flow-scripts Docker image `openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510`, platform sky130hd,
CORE_UTILIZATION 40, PLACE_DENSITY 0.6, clock target 4.5 ns. Designs: `eda/pnr/slices.sv` — 4 one-round pipeline
stages (START 20..23) with narrow I/O (serial input shift register, XOR-folded output), so the measured path is the
round register-to-register path. Configs in `eda/pnr/slice_*`, finish reports in `eda/pnr/results/`.
Includes placement, clock tree, global and detailed routing, parasitic-aware timing, default-activity power.

| Slice | Worst slack @4.5 ns | Achieved period | fmax | Design area | Power @4.5 ns clock (default activity) | Energy per cycle (power x 4.5 ns) |
| --- | --- | --- | --- | --- | --- | --- |
| baseline round (`sha256_rounds`) | -2.50 ns | 7.00 ns | 142.9 MHz | 114,526 um2 | 60.4 mW | 0.272 nJ |
| pc round (`sha256_rounds_pc`) | -1.27 ns | 5.77 ns | **173.3 MHz (+21%)** | 125,268 um2 (+9.4%) | 65.6 mW | 0.295 nJ (+8.6%) |

All values PNR:sky130 for these slices. Throughput per area (1 result/cycle): pc +10.8% over baseline.
Energy per cycle: pc +8.6% HIGHER (power is reported at the SDC clock 4.5 ns for both; an earlier version of this
doc multiplied by each design's own period and wrongly claimed -10%). Power uses default switching activity, so
absolute values mean little. pc trades about 9% more area and energy per operation for about 21% higher fmax. The slice includes an input shift register and output XOR that both designs share, which dilutes the
difference; the SYNTH:sky130 range for full 64-stage cores was +13% to +24%. Consistent with the SYNTH result (one run per design; both miss timing at 4.5 ns).
Not silicon. Full Miner Core PNR is too large for this 2-vCPU machine (estimated hours) — next: a larger slice or a
cloud machine.

Reproduce: `dockerd &`, copy `eda/pnr/*` and the RTL files into a work dir `src/`, then
`docker run --rm -v <work>:/work openroad/orfs:latest bash /work/src/run.sh` (scripts `eda/pnr/run.sh`, `run16.sh`).
