# ADR-012: Engine v2 generates architectures itself; success is measured against the market

Status: accepted 2026-12-23 (founder's instruction in the project thread; implementation by Claude; independent audit: see `docs/audits/`).
Refines ADR-010 and roadmap §3. SHA-256d is closed (ADR-011).

## Context
Founder, 2026-12-23: "Close SHA-256. Make the engine produce new architectures by itself and research continuously;
Claude enters the needed knowledge and code, then leaves it to the engine. The success criterion must not be
something we found; it must be a race with the market." The continuous search must not use Claude (usage quota).
The founder did not name the workload; ADR-010 names ML-KEM-768, so engine v2 starts there (assumption, stated to the founder).

## Decision
1. **First block: the ML-KEM forward NTT** (n=256, q=3329, 7 layers). It is the core of every ML-KEM accelerator and
   has the most published hardware numbers to race against.
2. **Engine v2 (`chip-design-engine/v2/`) generates structure, not parameters.** Genome: lanes P, word width W,
   a global GF(2) address-to-(bank, slot, row) map, a per-layer GF(2) schedule (which butterfly runs in which lane and
   cycle), crossbar style, index carrying, twiddle storage, pipeline registers, hazard policy, and a modular-reduction
   circuit. Operators (lanes, schedule, hazard, bankmap, routing, style, pipeline, gap, reduction, invent_reduction,
   crossover) are chosen by a UCB1 bandit that learns from outcomes; a least-squares surrogate learnt from the design
   memory filters clearly dominated children. The engine invents reduction circuits (fold sequences) and accepts
   them only after an exhaustive proof over all 11,075,585 products.
3. **Verification before measurement.** Every candidate is statically checked (conflict-free banks, single row per bank
   per cycle, invertible maps, exact hazard analysis), then simulated (Icarus) against the FIPS 203 golden model on
   10 vectors; the SIM cycle count must equal the static prediction. Failures and timeouts are recorded.
4. **Market criterion (replaces "beat our own best design").** The race is run against published FPGA NTT designs
   (`workloads/ntt_mlkem/market.json`, sources per row). Metric: LUT x cycles, with FF and DSP reported; a design
   `beats` a competitor only if it is no worse on every axis both report.
   - Gate M1 (indicative): an engine design reaches LUT x cycles <= the market leader (today Itabashi et al., DSD 2022:
     274 LUT x 902 cycles), DSP not higher.
   - Gate M2 (same function): the engine also generates the inverse NTT (all leaders do both), then M1 again.
   - Gate M3 (same conditions): competitor RTL (where open) and ours through the same flow, or both through
     place-and-route on the same FPGA family, including fmax. Only M3 allows the word "better than the market".
5. **Labels.** cycles = SIM; LUT/FF/DSP = SYNTH:xc7-yosys (Yosys synth_xilinx, not Vivado, no P&R, fmax not measured);
   delay/kGE = SYNTH:sky130 (Yosys + ABC, no placement). Coefficient storage is excluded from logic, as in the papers.
6. **Continuous running without a model.** `run_search.sh` runs anywhere. Founder decision (decision card,
   2026-12-23 16:56 UTC): GitHub, once a day for 5 hours. `.github/workflows/engine-search.yml` runs the search on a
   standard runner (public repository: no minutes billed), resumes from and saves to the `engine-memory` branch
   (one memory file per run, so no file outgrows git hosting limits), and writes the report to the run summary.
   This is the only heavy job allowed on GitHub (CLAUDE.md compute rules). Rejected for now: a Hetzner server
   (~9 EUR/month + VAT), not running continuously.
   Known limits: GitHub disables scheduled workflows in public repositories after 60 days without repository
   activity (re-enable with one tap in the Actions tab); the memory is loaded whole at start, so it needs
   compaction once it passes roughly 100,000 records.

## Consequences and limits
- Today's comparison is not same-condition: Yosys vs Vivado P&R counts, forward-only vs NTT+INTT, no FPGA fmax.
- Engine-generated means "not written by a human in this repository"; novelty against the literature is not claimed.
- Not yet in the space: radix-4 / merged layers, lazy reduction across layers, streaming (SDF/MDC) pipelines, the
  inverse NTT, Keccak. They are the next operators/generators.
