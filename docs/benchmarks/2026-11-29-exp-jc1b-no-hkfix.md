# EXP-JC1b — Job-constant flip-flop removal without the hkw override (HKFIX=0)

Date: 2026-11-29 (nightly R&D loop, one experiment). Follow-up of EXP-JC1
(`docs/benchmarks/2026-11-28-exp-jc1-job-constant-ffs.md`), which was rejected because the ABC mapped
delay rose +11.3 %. Hypothesis tested: the slowdown comes only from the `hk_fix` override (a 32-bit adder
fed from the job ports in front of the round logic of stages 1–3).
Acceptance rule (set before the run, same as EXP-JC1): cell area ≤ -1 % **at the same delay**, FUNCTIONAL first.

## Design
`sha256-virtual-asic/rtl/sha256d_miner_jc.sv` gets a parameter `HKFIX` (written by rtl-designer):
`HKFIX=1` (default) = EXP-JC1 unchanged; `HKFIX=0` = EXP-JC1b, `ahk[s+1] = hk_q` (the 96 registered hkw
flip-flops come back; the st_fix / w_fix overrides stay). No work is skipped (ADR-007 not involved).

## Correctness — FUNCTIONAL (SIM)
Independent verifier (formal-verification-engineer, did not read the jc RTL) extended
`tests/run_miner_jc_tests.py` / `tb_sha256d_miner_jc.sv` with `--hkfix` / `HKFIX`:
`python3 sha256-virtual-asic/tests/run_miner_jc_tests.py --hkfix 0,1 --rps 1,2,3,4` → **8/8 PASS**,
golden model bit for bit + cycle-by-cycle differential vs `sha256d_miner`, genesis nonce 2083236893 found in
every combination, all protocol phases (random, genesis, winner, wrap, proto, b2b, randproto), 0 mismatches.
The HKFIX=0 and HKFIX=1 simulation binaries differ (parameter reaches the DUT). pytest wrapper now covers both.
Not done: formal equivalence (SymbiYosys).

## PPA — RPS=1, one script, same machine, same session (`eda/exp-jc1b/run_jc1b.sh`)
Yosys 0.33 `synth -flatten; dffunmap; opt_clean -purge; write_blif -gates`, then
`yosys-abc: read_lib (sky130_fd_sc_hd tt_025C_1v80); strash; map -D 5000; print_stats` (the same pre-buffer
command as the EXP-JC1 update; ABC `buffer` still fails on jc BLIFs). Cell area/FFs: same flow then
`dfflibmap; abc -liberty -D 5000; stat -liberty`. Label **SYNTH:sky130 (ABC map, pre-buffer, no wires, no clock tree)**.
The base and JC1 numbers reproduce yesterday's values exactly (4,358.62 ps / 4,850.46 ps).

| Metric | sha256d_miner | jc HKFIX=1 (JC1) | jc HKFIX=0 (JC1b) | JC1b vs base |
|---|---|---|---|---|
| ABC mapped delay | 4,358.62 ps (36 lev) | 4,850.46 ps (38 lev) | **4,358.62 ps (36 lev)** | **0.0 %** |
| Flip-flops (dfxtp_1) | 78,595 | 77,059 | 77,155 | **-1,440 (-1.83 %)** |
| Cells | 231,697 | 232,821 | 230,275 | -0.61 % |
| Cell area | 2.7896 mm² | 2.7550 mm² | 2.7610 mm² | **-1.02 %** |
| Hashes/s/mm² (derived from pre-buffer delay; not an fmax) | 82.25 M | — | 83.10 M | **+1.03 %** |

Delay and area come from two separate ABC mappings with the same flow for all three designs.
Hashes/s/mm² here is derived from the pre-buffer ABC delay (229.4 MHz, no wires, no fanout buffering) and
cell area; it is a SYNTH:sky130 estimate, not a physical clock rate.

## What this shows
- The hypothesis holds: removing only the `hk_fix` override restores the mapped delay bit-identically
  (same depth, same value), so the +11.3 % of JC1 came entirely from the port-fed hkw adders.
- The remaining st/W overrides cost no logic depth in the ABC map.

## Limits (must be read with the numbers)
- Area gain -1.02 % is just past the -1 % threshold; it is small and ABC-dependent.
- Pre-buffer ABC delay ignores fanout: in JC1b the job ports st3/w16/w17 still fan out unbuffered to the
  first ~15 stages. Their real cost (buffer trees, wire) is only visible in buffered STA / PNR. measured: no.
- The combinational area did not shrink (+0.02 % in the stat netlist); all of the saving is the 1,440 FFs.
- Power / energy per hash: not measured tonight (no OpenSTA run; vectorless power would be an upper-bound
  anyway, see JC1 audit F14). Energy per hash (J/TH) change: measured: no. Expected direction: the 1,440 removed FFs
  hold job constants (low data activity), so the saving is mostly clock-pin power.
- RPS=1 only. Expected FF savings at RPS 2/3/4 are smaller (JC1 estimate minus hkw FFs).
- Robustness: like JC1, JC1b depends on the job protocol (ports stable while run=1); a host that violates it
  breaks jc only (JC1 audit F3).

## Verdict
FUNCTIONAL (SIM). Pre-set criterion met nominally at SYNTH:sky130 (pre-buffer ABC): area -1.02 % at equal pre-buffer mapped delay. The margin (0.02 pp, ~630 µm², ~31 FFs) is smaller than the observed ABC mapping variation, and the whole gain is FFs. Status: **candidate (not kept)**. Promotion needs buffered timing (ABC `buffer` or PNR:sky130) and formal equivalence, per the JC1 audit.
Novelty: none claimed (removing job-constant registers is standard practice).
Audit: `docs/audits/2026-11-29-EXP-JC1b.md`.

## Reproduce
```
python3 sha256-virtual-asic/tests/run_miner_jc_tests.py --hkfix 0,1 --rps 1,2,3,4   # FUNCTIONAL, ~2.5 min
bash eda/exp-jc1b/run_jc1b.sh /tmp/jc1b                                              # ~35 min, 7 GB RAM, sequential
```
