---
name: virtual-hardware-simulation
description: Running designs in the virtual hardware lab: Verilator/Icarus simulation, architectural models, gem5, simulation speed and labelling. Use when simulating any SAVRAN design.
---

# Virtual hardware simulation

- RTL: Verilator (`--binary`) for speed, Icarus for quick checks.
- Architecture models in Python/Rust (L0-L2); gem5 later for CPU studies.
- RTL simulation is thousands to millions of times slower than hardware; it proves correctness and cycle counts, not speed. Label results `SIM`.
- Cycle counts from RTL are exact for the design; time per hash needs a frequency from `SYNTH`/`PNR`.
