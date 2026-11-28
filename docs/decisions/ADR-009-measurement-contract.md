# ADR-009: Measurement contract for miner PPA

Status: accepted (2026-11-28). Source: Ar-Ge masası #1 (`docs/research/2026-11-28-arge-masasi-1.md`), which found the
energy definition spread over several benchmark files (11.0 vs 14.9 nJ for the same run).

## Definitions
- **hash** = one complete SHA-256d of one 80-byte header with one nonce (two compressions after the midstate).
  AsicBoost lanes count each version as one hash.
- **throughput** = hashes per second at a stated clock = f × hashes per cycle (II from simulation, SIM).
- **energy per hash (primary metric)** = total power ÷ throughput, with power and throughput taken **at the same clock**.
  - Report A (default): power at the SDC target clock × target period ÷ hashes per cycle.
  - Report B (also given for PNR): same, at the achieved fmax. If power was not re-run at fmax, scale only the dynamic
    part (`P_dyn × f_max/f_target`); never multiply power at one clock by the period of another.
- **density** = throughput at fmax ÷ area. Area = standard-cell area for SYNTH; core area *and* cell area for PNR (both reported).
- **Corner**: sky130_fd_sc_hd tt_025C_1v80 (1.80 V). The library does not model < 1.28 V; no voltage-scaling claims.
- **Clock tightness**: designs compared at PNR must have target/fmax-period ratios within ±5 % (EXP-0012 audit).
- **Switching activity**: every power number states its source: `vectorless <a>` (OpenSTA global activity) or
  `traced <testbench, window>` (VCD from a gate-level nonce scan, ARGE-M2). From ARGE-M2 on, the headline energy uses
  traced activity; vectorless numbers stay as a secondary column.
- **Label** per CLAUDE.md: SYNTH:sky130 / PNR:sky130 etc.; traced does not change the label.

## Primary objective
Energy per hash (J/TH), founder decision 2026-11-28 (default when unspecified). Density is the secondary objective;
a change that improves energy but loses > 20 % density needs an explicit note.

## Target (provisional, from masa #1)
"Best in sky130" claim only when one design reaches, at PNR:sky130 with traced activity, < 7.5 nJ/hash and
> 45 MH/s/mm² at the same time, against a published open sky130 SHA-256d miner measured with the same contract
(none found so far; our own RPS=1 PNR is the baseline).

## Consequences
- Existing benchmark files are not rewritten; new results follow this contract and name the report (A/B).
- `hardware-benchmarking` skill rules apply on top of this.
