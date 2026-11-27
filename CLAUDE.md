# SAVRAN VIRTUAL CHIP

## Vision (do not narrow this)
An AI hardware research platform that does not only simulate existing processors but
**discovers processor architectures that have not been designed yet** and improves them
measurably. Three goals to protect:

1. **SAVRAN Virtual Chip** — build, run and compare many processor/accelerator
   architectures (CPU, GPU-like, NPU, systolic, dataflow, ASIC pipelines, hybrids) in a
   virtual environment.
2. **AI Chip Discovery Engine** — AI proposes, designs, verifies, measures and evolves new
   architectures, not just tunes known ones. Long-term target: search spaces of millions
   of design combinations (cheap filters first, expensive flows last).
3. **Self-Evolving Hardware** — the system learns from every experiment (including
   failures) and changes its own architectures and search strategy.

SHA-256d (Bitcoin) is the **first provable experiment**, not the final product.

## Evidence rules (mandatory)
Correctness status (not a performance number): `FUNCTIONAL` = matches the golden model.
Every performance number carries exactly one label:
- `SIM` — measured in simulation (RTL or architectural model)
- `SYNTH:<pdk>` — post-synthesis area/timing estimate (Yosys), process named
- `PNR:<pdk>` — place-and-route physical estimate (OpenROAD), process named
- `FPGA` — measured on real FPGA hardware
- `SILICON` — measured on real silicon

Never present SIM or SYNTH numbers as physical performance. No superiority claim without
same workload, same correctness conditions, reproducible scripts. Unmeasured = "measured: no".

## Correctness rules
- Every RTL design must match `sha256-virtual-asic/golden/sha256_golden.py` (or the golden
  model of its own workload) bit for bit before any PPA number is recorded.
- Optimizations that skip work (early reject, precompute) must be proven equivalent to
  the full computation. See `docs/decisions/ADR-007-early-reject.md`.
- Failed designs are recorded with the failure reason; they are data, not waste.

## Review rules
- No agent approves its own work. The `independent-auditor` agent reviews every performance or
  novelty claim before merge; `formal-verification-engineer` writes tests independently of `rtl-designer`.
- Decisions go to `docs/decisions/ADR-xxx-*.md`.

## Layout
- `sha256-virtual-asic/` golden model, RTL, tests for the first experiment
- `docs/` decisions, research, audits
- `.claude/agents`, `.claude/skills` agent team and skills
- `.github/workflows` CI (every workflow has `push` and `workflow_dispatch` triggers)

## Owner
The founder works from an Android phone. Claude runs the work, merges PRs itself, and
tells the founder only the steps he must do himself, one by one, as copy-paste lines.

## Continuing work (any account)
Read `HANDOFF.md` first: it holds the goals, the founder's wishes, what is done, and the exact next step.
Update `HANDOFF.md` at the end of every work session.
