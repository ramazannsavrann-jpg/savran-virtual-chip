---
name: chip-architecture
description: Processor and accelerator architecture families, microarchitecture, memory hierarchy and interconnect design for SAVRAN. Use when designing or comparing architectures or writing SVIR.
---

# Chip architecture

Families and where they win: CPU (branchy code), SIMT/GPU (data-parallel), systolic/NPU (matrix), vector, dataflow, fixed pipeline/ASIC (one algorithm), CGRA, PIM, hybrids.

Main limits to attack: memory wall (moving data costs more than computing), power wall/dark silicon, interconnect energy, Amdahl.

Memory per workload: SHA-256 scratchpad-first and register heavy; GEMM tiled SRAM with reuse; NPU weight- or output-stationary; CPU cache hierarchy; GPU shared memory and coalescing.
Interconnect: start with star + central DMA, SVIR must allow ring/mesh/torus NoC.

Fidelity ladder: L0 analytical, L1 functional, L2 cycle-approximate, L3 RTL, L4 synthesis/PnR, L5 FPGA, L6 silicon.
Write architectures in SVIR (`svir/schema/svir-v0.schema.json`).
