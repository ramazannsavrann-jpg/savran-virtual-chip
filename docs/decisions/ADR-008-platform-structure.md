# ADR-008: Platform structure, SVIR and evaluation cascade

Status: accepted (2026-11-27). Merges the Claude research report with the founder's review
and an external (Perplexity) review.

## Platform identity
SAVRAN Virtual Chip
- Universal Virtual Chip Architecture
- AI Chip Discovery Engine
- Self-Evolving Hardware Engine
- Verification & Benchmark System
- Execution Backends (RTL simulation and native C++/Rust engine, kept separate and checked for equivalence)

SHA-256d is the first reference workload, not the product.

## SVIR (SAVRAN Virtual Intermediate Representation)
One parametric description format for every architecture family (CPU, GPU-like, NPU/systolic,
dataflow, fixed ASIC pipeline, hybrids). The AI engine generates and mutates SVIR; RTL,
native engine and models are produced from it. First version: YAML + JSON Schema, star
interconnect + central DMA, schema already allowing mesh/torus NoC.

## Evaluation cascade (path to millions of variants)
| Stage | Variants | Check | Label |
| --- | --- | --- | --- |
| 1 | 10,000+ | schema validity, analytical model (L0) | analytical |
| 2 | 1,000 | functional test vs golden model | SIM |
| 3 | 100 | Yosys synthesis | SYNTH:<pdk> |
| 4 | 10 | OpenROAD place and route, power | SYNTH:<pdk> |
| 5 | 1 | deep analysis, auditor review, later FPGA | FPGA / SILICON |

## Design memory
Per variant: SVIR params, RTL diff, test results, synthesis results, PPA estimate, native benchmark,
failure reason, which agent decided what, which hypothesis it tested.

## Search strategy
Phase 1: genetic algorithm + Bayesian optimization (Optuna). Phase 2: MCTS and LLM-guided refinement.

## Corrections to the external review (recorded so they are not reintroduced)
1. A bitwise MSB-first comparison loop is just the full 256-bit compare; it cannot run before the hash
   exists. The only round-skipping early exit is on H7 (`e60 + 0x5BE0CD19`), see ADR-007. The loop must
   also PASS when all bits are equal (`<=`).
2. With midstate, the nonce is W3 of block 2, so rounds 3..63 of that block are recomputed per nonce
   (only rounds 0..2 are precomputable), not "only the last rounds".
3. The second SHA-256 cannot start before the first finishes; only its constant padding words
   (W8..W15) and dependent schedule terms are precomputed.
4. Claimed "about 1.86 compressions per nonce" and the cited works (Agentic Architect, HORIZON, EvolVE)
   are not yet verified by us; to be checked by the researcher agent before being cited.
