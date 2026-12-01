# ADR-010: The discovery engine is the core technology; ML-KEM-768 is the first commercial validation workload

Status: accepted by the founder, 2026-12-01. Supersedes nothing; refines the vision in CLAUDE.md (unchanged).

## Context
SHA-256d gave a working, audited RTL → PNR → traced-power flow, formal stage equivalence and a first DSE engine. Bitcoin
mining chips cannot be competed with (process/capital gap, class F). The founder wants a platform that discovers
architectures and produces commercially valuable IP, not an open-ended research lab.

## Decision
1. The SAVRAN discovery engine — architecture generation, optimisation, verification, measurement — is the core
   technology. Workloads exist to validate it.
2. Validation workload 1: SHA-256d, closed by 2026-12-31 (`docs/plans/2026-12-01-master-roadmap.md`, Stage 0).
3. First commercial target workload: post-quantum KEM **ML-KEM-768** (FIPS 203); 512/1024 and ML-DSA are evaluated only
   at the Stage-2 gate.
4. Starting budget is zero. Paid hardware, silicon, services or subscriptions need explicit founder approval per purchase.
5. Engine success is judged by the capability metrics in the roadmap §3, not by running on two workloads.
6. Comparisons are same-condition and five-axis (area, energy, latency, throughput, security); a single ratio is never
   the success criterion.
7. Dates are targets: 2027-09 is a technical prototype target, the first paid licence is a separate commercial
   milestone, and no competitive date is promised. Competitive success is declared only with measured same-condition
   comparisons against real competitors and customer validation.
8. Every stage ends in a continue / fix / stop decision with measurable criteria.

## Consequences
- No new workload starts before the ML-KEM-768 gate. Failure on a workload is reported and leads to re-planning, never
  to a silent switch.
- Engine metrics (generation share, hypervolume vs exhaustive, surrogate error, verification coverage) are instrumented
  from December on, on SHA-256d.
