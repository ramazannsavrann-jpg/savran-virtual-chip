---
name: hardware-benchmarking
description: Rules for recording and comparing performance numbers in SAVRAN (SIM / SYNTH / FPGA / SILICON labels, fair comparison, reproducibility). Use whenever a benchmark, PPA result or comparison is written.
---

# Benchmark rules

Every number has one label: `SIM`, `SYNTH:<pdk>`, `FPGA`, `SILICON`.

A result record contains: design id (git hash), parameters, workload, correctness check result,
metric, value, unit, label, tool versions, command to reproduce.

Comparisons require: same workload, same data, same correctness condition, same method.
SYNTH numbers from an open 130 nm PDK are only valid for relative comparison between SAVRAN
variants, never against commercial 5 nm chips.

Reference points (real, manufacturer data): Antminer S21 XP 270 TH/s, 13.5 J/TH (SILICON, vendor spec).
