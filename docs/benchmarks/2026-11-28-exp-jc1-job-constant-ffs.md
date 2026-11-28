# EXP-JC1 — Remove job-constant flip-flops from Miner Core v1 (hash 1)

Date: 2026-11-28 (nightly R&D loop). Item 4 of the top-5 list in
`docs/research/2026-11-27-sha256d-asic-literature.md` / HANDOFF section 7.
Acceptance rule set before the run: cell area ≤ -1 % at the same fmax, FUNCTIONAL first.

## Design
`sha256-virtual-asic/rtl/sha256d_miner_jc.sv` (module `sha256d_miner_jc`, written by rtl-designer).
Same ports, RPS parameter, latency and cycle behaviour as `sha256d_miner`. In hash 1, pipeline-register
fields that only hold per-job constants are fed combinationally from the job ports instead of being
registered stage after stage (the job ports are stable while run = 1, JOB PROTOCOL):
- input state register (= st3) — 224 live FFs (the h word was already dead),
- copies of st3 words after rounds 3, 4, 5 (b,c,d,f,g → c,d,g → d): 160 + 96 + 32 FFs,
- hkw for rounds 4, 5, 6 (G+K4+W4, F+K5, E+K6): 96 FFs,
- W16 / W17 while they sit in the message window (n ≤ 13 / n ≤ 14): 928 FFs.
No work is skipped (all 61 + 61 rounds still computed), so ADR-007 does not apply. Hash 2 unchanged.
Finding on the side: the `h` flip-flops are already removed by synthesis in `sha256d_miner` at every
stage except the last (hkw carries h), so 224, not 256, state FFs per boundary.

## Correctness — FUNCTIONAL (SIM)
`sha256-virtual-asic/tests/run_miner_jc_tests.py` (written independently by formal-verification-engineer,
without reading the jc implementation): golden model bit for bit **and** cycle-by-cycle differential
against `sha256d_miner`, RPS = 1, 2, 3, 4. Tests: random jobs, genesis nonce 2083236893 found exactly,
start nonce = winning nonce, II=1 + wrap, job change while run=0, back-to-back job changes in the same
cycle run drops (10 jobs, partial fills, LAT-1 / LAT-2 runs), 24 random protocol phases with junk on the
ports and reset pulses. Result on the final RTL (md5 5c63e361…): all PASS, 0 mismatches. In CI (`rtl` job).
Mutation check (run by the verifier in scratch, stand-ins kept in `eda/exp-jc1/shim_ok.sv` / `shim_mut.sv`, no
script in CI): a stand-in that sees st3 three clocks late fails proto/b2b/randproto at RPS=4.
Note (audit F3): jc tolerates less protocol violation than the baseline — a host that changes st3/w16/w17
while run=1 breaks jc only. A protocol assertion is a follow-up.
Not done: formal equivalence (SymbiYosys) under the "ports stable while run=1" assumption.

## PPA — RPS=1, same flow for both designs on the same machine
Flow: `synth_netlist.ys` (Yosys 0.33, `abc -D 5000`, sky130_fd_sc_hd tt_025C_1v80), then vectorless
OpenSTA power (`synth/power/sta_power.tcl`, ORFS Docker), clock 5.0 ns. Label **SYNTH:sky130**
(no wires, ideal clock, no clock tree).

| Metric | sha256d_miner | sha256d_miner_jc | Change |
|---|---|---|---|
| Flip-flops (dfxtp_1) | 78,595 | 77,059 | **-1,536 (-1.95 %)** |
| Cells | 231,828 | 232,841 | +1,013 (+0.44 %) |
| Cell area | 2.7894 mm² | 2.7525 mm² | **-1.32 %** |
| Power, activity 0.10 | 0.748 W | 0.735 W | -1.7 % |
| Power, activity 0.25 | 0.909 W | 0.895 W | -1.5 % |
| Power, activity 0.50 | 1.179 W | 1.162 W | -1.4 % |
| Energy/hash @200 MHz, act 0.25 | 4.55 nJ (≈4,550 J/TH) | 4.48 nJ (≈4,480 J/TH) | -1.5 % |

Power totals are OpenSTA's 3-significant-digit outputs (act 0.5 = sequential + combinational sum).
Caveat (audit F14): vectorless power gives every net the same activity. The removed FFs hold job
constants whose D inputs do not toggle while run=1, so their data power is overstated in the baseline and
the -1.4…-1.7 % saving is an upper-bound-style estimate, not a supported magnitude; what is solid is the
FF/clock-pin count (-1.95 %). Energy/hash and J/TH are per clock at a fixed 5 ns clock, SYNTH, no wires,
no clock tree.
Raw logs and scripts: `eda/exp-jc1/` (stat_*.txt, sta_power_*.log, sta_timing_*.log, abc_timing_*.log, run_jc.sh).

### fmax — NOT measured for the jc variant (measured: no)
- The ABC timing step used by `run_synth_sky130.py` (`map -D 5000; buffer; topo; stime`) gave 4,982 ps
  for the baseline but failed on the jc BLIF ("node has no fanout"; with `opt_clean -purge` + `sweep`:
  segfault). Not resolved tonight.
- Plain OpenSTA on the two unbuffered `abc -D 5000` netlists (no fanout repair, so absolute values are
  meaningless): worst reg→reg 13.65 ns (logs `eda/exp-jc1/sta_timing_*.log`) (base) vs 13.96 ns (jc), worst input→reg 11.92 vs 13.41 ns. The
  jc input paths are longer because the job ports now fan out, unbuffered, to many stages. In a real
  chip these ports would presumably come from one shared, buffered job register (assumption); this must be checked in PNR.
- The PNR critical path of the baseline (EXP-0010) is in hash 2 (`hb[17]→hb[18]`), but this says nothing
  about jc: jc adds new port → round-3 and port → ~15-stage paths. Only PNR (or a working ABC run) decides.

### Hashes/s/mm²
At equal clock: +1.34 % (area only). **Not claimed** until jc fmax is measured (ABC or PNR).

## Verdict
FUNCTIONAL. Only the area half of the pre-set criterion is met (-1.32 % ≤ -1 %); the "at the same fmax"
half is unmeasured, so the criterion is **not yet met**. Status: **candidate (not counted as kept)** until jc
fmax is measured (fix the ABC "node has no fanout" failure, or PNR:sky130). Audit: docs/audits/2026-11-28-EXP-JC1.md.
Small gain if fmax holds (open); the big levers remain RPS (EXP-0011), AsicBoost (EXP-AB1) and latches (EXP-LAT1).
The jc change composes with RPS: expected FF savings 1,536 / 832 / 608 / 480 for RPS 1 / 2 / 3 / 4
(832 at RPS=2: generic Yosys `stat` before ABC, 39,740 → 38,908 `$_DFF_P_`, logs
`eda/exp-jc1/rps2_generic_stat_*.txt`; no PDK, flip-flop count only).
Novelty: none claimed. Removing job-constant registers is standard practice (cf. Intel US10142098 cited in the
literature review). Only the flip-flop part of literature item 4 was done; the Ca/Ce precompute part was not.

## Reproduce
```
python3 sha256-virtual-asic/tests/run_miner_jc_tests.py            # FUNCTIONAL, ~1-2 min
# netlist: synth_netlist.ys with both RTL files read, `chparam -set RPS 1 sha256d_miner_jc`,
#          `synth -top sha256d_miner_jc -flatten`; rename the module to sha256d_miner in the netlist
#          (as rps_sweep.sh does) and run synth/power/sta_power.tcl in openroad/orfs.
```
Run one Yosys job at a time on a 7 GB machine (parallel full synth runs out of memory).

## Update 2026-11-28 (later): fmax estimate — jc is SLOWER
ABC `buffer` fails on the jc BLIF (also with `write_blif -noalias`, as suggested by ChatGPT); the failing step is
`buffer` ("node 413430 has no fanout"), `strash` and `map` succeed. Comparison without `buffer`, same command for
both (`read_blif; strash; map -D 5000; print_stats`), label **SYNTH:sky130 (ABC map, pre-buffer, no wires)**:

| | sha256d_miner | sha256d_miner_jc |
|---|---|---|
| ABC mapped delay | 4,358.6 ps (36 levels) | 4,850.5 ps (38 levels) — **+11.3 %** |

Logs: `eda/exp-jc1/abc_map_prebuffer_*.log`. Likely cause (hypothesis, not yet proven): `hk_fix` puts a 32-bit
adder (G + K4 + W4 etc., from the job ports) in front of the round logic of stages 1–3, adding two logic levels
to those stages' paths; in the baseline that sum was computed one stage earlier and registered.
Consequence: at -1.32 % area and ~-10 % fmax, hashes/s/mm² would DROP ~9 % → **EXP-JC1 in its current form is
REJECTED** (recorded in design memory). Follow-up EXP-JC1b: same change without the `hk_fix` override (keeps the
96 hkw flip-flops, still removes 1,440), then repeat the same pre-buffer ABC comparison.
