# ARGE-M4: traced power for Miner Core RPS=3 and RPS=4

Date: 2026-11-28. Label: **SYNTH:sky130** (Yosys netlist, no wires, ideal clock, no clock tree; tt_025C_1v80, 1.80 V).
Contract: ADR-009, Report A at the 5 ns clock, 1 hash per cycle (II=1, SIM). RPS=3/4 cannot run at 5 ns (SYNTH fmax
85.5 / 60.7 MHz, EXP-0011); energy/hash here is energy per cycle under ADR-009 Report A (dynamic power, frequency-independent). Method identical to ARGE-M2
(`eda/trace-power/reproduce.sh <R>`), zero-delay gate-level simulation, glitches not included.
Run on GitHub-hosted runners (run 46163568847), before the 2026-11-28 compute rule moved heavy jobs to Hetzner;
that workflow is removed in this change. Status: audited (`docs/audits/2026-11-28-ARGE-M4.md`).

## Netlist correctness (zero-delay gate-level FUNCTIONAL on the window)
| Netlist | Flip-flops | Consecutive nonces (nonce + H7) | Wrong | `found` errors | Genesis nonce |
|---|---|---|---|---|---|
| RPS=3 | 26,789 | 306 | 0 | 0 | found |
| RPS=4 | 20,328 | 316 | 0 | 0 | found |
(`eda/trace-power/logs/gate_sim_rps{3,4}.log`)

## Power and energy at 5 ns (SYNTH:sky130), with ARGE-M2 rows
| RPS | Cell area | Traced power | **Traced energy/hash** | vs RPS=1 | vs RPS=2 | Vectorless 0.25 energy | Traced ÷ vectorless 0.25 | Seq / comb |
|---|---|---|---|---|---|---|---|---|
| 1 | 2.789 mm² | 1.08 W | 5.40 nJ | — | | 4.55 nJ | ×1.19 | 78 / 22 % |
| 2 | 2.029 mm² | 0.750 W | 3.75 nJ | -31 % | — | 2.75 nJ | ×1.36 | 61 / 39 % |
| 3 | 1.758 mm² | 0.614 W | **3.07 nJ** | -43 % | -18 % | 2.15 nJ | ×1.43 | 51 / 49 % |
| 4 | 1.626 mm² | 0.545 W | **2.73 nJ** (2.725) | -50 % | -27 % | 1.84 nJ | ×1.48 | 44 / 56 % |
All pins annotated (0 unannotated) in `eda/trace-power/logs/sta_trace_rps{3,4}.log`; no "did not converge" warning.
Mean switching activity from the VCD: 0.427 (RPS=3), 0.428 (RPS=4) (`logs/activity_rps*.log`).
Cell areas from this run's Yosys (`logs/stat_rps{3,4}.txt`) differ by < 0.3 % from EXP-0011 (1.762 / 1.625 mm²).

## Findings
- **Energy keeps falling with RPS when traced (zero-delay SIM)**: -43 % (RPS=3) and -50 % (RPS=4) vs RPS=1, against
  -53 % / -60 % claimed by EXP-0011 with vectorless 0.25. The vectorless under-estimate grows with RPS (×1.19 → ×1.48),
  because the combinational share grows (22 % → 56 %) and that is where the 0.25 default is furthest from the traced 0.43.
- Diminishing returns: each step saves less (RPS 1→2 -31 %, 2→3 -18 %, 3→4 -11 %).
- **Not measured**: glitch power (zero-delay), wires and clock tree (SYNTH). Glitch power grows with logic depth, so the
  real RPS=3/4 gains may be smaller (hypothesis, measured: no). fmax falls with RPS (EXP-0011 SYNTH: 85.5 / 60.7 MHz),
  so density falls too.
- Next: RPS=4 equal-tightness PNR + traced power (ARGE-M5, config `eda/pnr/miner_rps4_t18`, 18 ns), on Hetzner.

## Reproduce
```
bash eda/trace-power/reproduce.sh 3   # and 4; local workspace or Hetzner (heavy: ~1 h each with 2 CPUs)
```
