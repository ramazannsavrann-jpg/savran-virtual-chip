# EXP-0008: first OpenROAD place-and-route (PNR:sky130) — round style comparison on a 4-stage slice

Flow: OpenROAD-flow-scripts Docker image `openroad/orfs:latest` (digest sha256:b7be8a1b7be7…), platform sky130hd,
CORE_UTILIZATION 40, PLACE_DENSITY 0.6, clock target 4.5 ns. Designs: `eda/pnr/slices.sv` — 4 one-round pipeline
stages (START 20..23) with narrow I/O (serial input shift register, XOR-folded output), so the measured path is the
round register-to-register path. Configs in `eda/pnr/slice_*`, finish reports in `eda/pnr/results/`.
Includes placement, clock tree, global and detailed routing, parasitic-aware timing, default-activity power.

| Slice | Worst slack @4.5 ns | Achieved period | fmax | Design area | Power (default activity) | Energy per cycle |
| --- | --- | --- | --- | --- | --- | --- |
| baseline round (`sha256_rounds`) | -2.50 ns | 7.00 ns | 142.9 MHz | 114,526 um2 | 60.4 mW | 0.423 nJ |
| pc round (`sha256_rounds_pc`) | -1.27 ns | 5.77 ns | **173.3 MHz (+21%)** | 125,268 um2 (+9.4%) | 65.6 mW | **0.379 nJ (-10%)** |

All values PNR:sky130 for these slices. Throughput per area (1 result/cycle): pc +10.8% over baseline; energy per
cycle -10%. The slice includes an input shift register and output XOR that both designs share, which dilutes the
difference; the SYNTH:sky130 range for full 64-stage cores was +13% to +24%. Direction confirmed after routing.
Not silicon. Full Miner Core PNR is too large for this 2-vCPU machine (estimated hours) — next: a larger slice or a
cloud machine.
