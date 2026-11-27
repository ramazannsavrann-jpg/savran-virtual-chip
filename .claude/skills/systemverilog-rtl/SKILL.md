---
name: systemverilog-rtl
description: SAVRAN SystemVerilog coding rules: synthesizable subset accepted by both Verilator and Yosys 0.33, parametric design, lint. Use when writing or reviewing RTL.
---

# RTL rules

- Must pass `verilator --lint-only -Wall` and parse in Yosys 0.33 (`read_verilog -sv`).
- Yosys 0.33 does NOT accept unpacked localparam arrays (`localparam logic [31:0] K [64] = '{...}`): use a function with `case` instead. Prefer flat packed vectors over unpacked arrays for state.
- No declarations inside always blocks; module-level `reg`/`integer` only.
- Parameters for unroll, pipeline depth, core count. Check legality with `initial` + `$fatal` only in simulation-friendly code.
- Reference: `sha256-virtual-asic/rtl/sha256_core.sv`.
