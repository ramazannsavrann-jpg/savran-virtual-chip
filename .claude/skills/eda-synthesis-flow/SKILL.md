---
name: eda-synthesis-flow
description: Yosys synthesis and OpenROAD place-and-route on open PDKs, plus power-performance-area reporting. Use when producing area, frequency or power estimates.
---

# EDA flow

1. Generic: `yosys` synth + abc gates -> cell counts, label `SYNTH:generic` (relative only).
2. PDK synthesis: sky130 `sky130_fd_sc_hd` liberty, `dfflibmap` + `abc -liberty -D <ps>` -> area um2 and logic delay, label `SYNTH:sky130`.
3. OpenROAD-flow-scripts (Docker) -> placement, CTS, routing, STA, power, label `PNR:sky130`.
Always record corner (e.g. tt_025C_1v80), clock target, tool versions.
PPA comparison metric for hash cores: hashes per second per area = (1/cycles per hash) x fmax / area.
