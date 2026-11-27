---
name: compiler-llvm-mlir
description: Software backends from SVIR: native C/C++ code generation, LLVM, MLIR, CIRCT, JIT. Use for compiler or code-generation work.
---

# Compiler and software backend

- Do not assume RTL can be turned into fast C++ automatically: Verilator output is a simulator, not an optimised engine.
- Software backend = code generated from SVIR/algorithm description with its own optimisations (SIMD, SHA-NI, multithreading, GPU kernels), checked against the same golden vectors.
- Later: MLIR dialect for SVIR, CIRCT for hardware generation, LLVM backend for custom ISAs.
