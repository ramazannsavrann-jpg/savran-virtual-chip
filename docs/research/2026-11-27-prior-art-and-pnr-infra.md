# Prior art, citation checks and PNR infrastructure (2026-11-27)

Sources: ChatGPT and Perplexity answers to Claude's questions; checked by Claude where noted.

## Citations
| Reference | Status |
| --- | --- |
| Chaves, Kuzmanov, Sousa, Vassiliadis, "Cost-Efficient SHA Hardware Accelerators", IEEE TVLSI 16(8), Aug 2008, DOI 10.1109/TVLSI.2008.2000450 | per ChatGPT + Perplexity (both agree); operation rescheduling / partial precompute of the round |
| Dadda, Macchetti, Owen, "The Design of a High Speed ASIC Unit for the Hash Function SHA-256 (384, 512)", DATE 2004, DOI 10.1109/DATE.2004.1269207 | per ChatGPT + Perplexity; h+K+W partial sums spread over pipeline stages |
| Courtois, Grajek, Naik, "The Unreasonable Fundamental Incertitudes Behind Bitcoin Mining", **arXiv:1310.7935** | VERIFIED by Claude (arXiv page). Abstract: mining reformulated as a CISO hashing problem; cost depends on a constant estimated at most 1.86 — this is the source of the "1.86 compressions" figure (ADR-008 item now sourced) |
| Courtois, Grajek, Naik, "Optimizing SHA256 in Bitcoin Mining", CSS 2014, CCIS 448, DOI 10.1007/978-3-662-44893-9_12 | per ChatGPT; not checked |
| arXiv:1402.1718 | VERIFIED by Claude: this is Courtois & Bahack, "On Subversive Miner Strategies and Block Withholding Attack in Bitcoin Digital Currency" — NOT the SHA-256 paper. Earlier citation (auditor, from memory) was wrong; corrected. |

## Published open sky130 SHA-256 cores (reference points, not yet checked by Claude)
| Project | Reported | Note |
| --- | --- | --- |
| Franck et al., MDPI Computers 13(1):9, 2024 (github.com/LDFranck/SHA-256) | 104,585 um2, 97.9 MHz, 51.9 mW, 65 cycles/block | full PNR; plain SHA-256, not SHA-256d |
| CDragon123-code/SHA-256 (GitHub) | 56,437 um2, 66.7 MHz, 20.3 mW, DRC/LVS clean | not peer-reviewed |
Comparable SAVRAN point: iterative core UNROLL=1, 65 cycles/compression (SIM) — our area/fmax numbers are SYNTH or
slice-PNR and not directly comparable until the iterative core gets its own PNR run.

## PNR infrastructure for the full Miner Core (~3.6 mm2, ~120k flip-flops)
ChatGPT: 8–16 vCPU / 32 GB suggested (Hetzner CX53 16 vCPU/32 GB ~EUR 0.047/h). Perplexity: 16 vCPU / 64 GB for
placement, 32 vCPU / 128 GB for full flow. Prices NOT verified by Claude; check before any purchase.
This 2-vCPU container: 4-stage slice PNR ~15 min; 16-stage slice > 1 h.

## Update 2026-11-28 — AI hardware-design agents verified (prior art for the Discovery Engine)
Found via Perplexity, titles and IDs re-checked by Claude web search on arxiv.org:
- Agentic Architect: An Agentic AI Framework for Architecture Design Exploration and Optimization — Kypriotis, Blasberg, Moiras, Skarlatos. https://arxiv.org/abs/2604.25083 (LLM code evolution + cycle-accurate simulation + cost models; CPU microarchitecture DSE).
- HORIZON — "Agentic Hardware Design as Repository-Level Code Evolution" — Yu, Deng, Pinckney, Khailany (NVIDIA). https://arxiv.org/abs/2606.28279 (evolves RTL, testbenches and verification files in a git worktree with an executable acceptance gate).
- EvolVE: Evolutionary Search for LLM-based Verilog Generation and Optimization — Hsin, Deng, Hsieh, Huang, Hung. https://arxiv.org/abs/2601.18067 (MCTS best for functional correctness, Idea-Guided Refinement best for optimisation).
Consequence: SAVRAN's agent loop (propose → RTL → independent verification → synth/PNR → design memory) has close prior art. No "first" claim; possible differentiation only through measured results on a fixed workload (SHA-256d, same PDK). Papers not yet read in full.
