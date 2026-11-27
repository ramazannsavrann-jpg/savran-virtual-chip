---
name: hardware-verification
description: Verification for SAVRAN RTL: golden-model comparison, vector testbenches with Verilator --binary, random tests, SymbiYosys formal properties and equivalence. Use after any RTL change.
---

# Verification

- Golden model first (`sha256-virtual-asic/golden/`). RTL must match bit for bit.
- Vector flow: Python writes `vectors.hex`, SV testbench reads with `$readmemh`, writes results, Python compares (see `sha256-virtual-asic/tests/run_rtl_tests.py`). Works with Verilator 5.020 without cocotb (cocotb 2.x needs Verilator >= 5.036).
- Include known vectors (NIST, real Bitcoin headers) plus random ones.
- Formal: SymbiYosys for properties like `valid_share -> !rejected` and for equivalence between variants.
- Report: vectors, mismatches, minimal failing input. A mismatch blocks every PPA number.
