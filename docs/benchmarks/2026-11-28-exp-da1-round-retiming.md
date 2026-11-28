# EXP-DA1 — Intel-style round re-timing (US10755242 "pre-addition of D") on Miner Core, RPS=2

Date: 2026-11-28. Literature item 2 of `docs/research/2026-11-27-sha256d-asic-literature.md` (HANDOFF section 7, item 2).
Acceptance rule set before the run (literature review): keep if hashes/s/mm² `SYNTH:sky130` ≥ +5 % **and** PNR slice fmax ≥ +8 %
**without** > +5 % energy/cycle.

## Design
`sha256-virtual-asic/rtl/sha256d_miner_da.sv` (module `sha256d_miner_da #(RPS, DA)`, round module `sha256_rounds_da`).
Same ports, latency, job protocol and cycle behaviour as `sha256d_miner`; only the round arithmetic differs. No flip-flop added
(DA=1 even ends with 69 fewer: 39,678 vs 39,747 dfxtp cells after synthesis; cause not analysed, most likely constant bits of the
initial DHKW that synthesis can fold).

| DA | Round arithmetic | Pipeline carries |
|---|---|---|
| 0 | baseline, identical to `sha256d_miner`: `T1 = HKW + Σ1(e) + Ch`, `e' = d + T1`, `a' = T1 + Σ0(a) + Maj` (T1 shared) | HKW = h + K + W |
| 1 | pre-added D **plus** flat a-sum (bundles two changes; pre-added D with shared T1 was not tested): `e' = DHKW + Σ1 + Ch` (3 operands), `a' = (DHKW − d) + Σ1 + Ch + Σ0 + Maj` (one flat sum), next `DHKW = c + g + K + W` | DHKW = d + h + K + W (replaces HKW bit for bit) |
| 3 | ablation added after the plan (**not pre-registered**), flat sums only: `e' = d + HKW + Σ1 + Ch`, `a' = HKW + Σ1 + Ch + Σ0 + Maj` (no shared T1, no pre-addition) | HKW |

The patent's "1-/2-cycle deferred A" was **not** implemented: its mechanism could not be verified from the patent text
(Ar-Ge masası #2, see below), so only the pre-addition of D (patent item b) and its ablation were tested.
No work is skipped (all 61 + 61 rounds computed); ADR-007 does not apply.

## Correctness — FUNCTIONAL (SIM)
The existing, independently written Miner Core test (`tests/run_miner_tests.py`, author formal-verification-engineer, unchanged logic)
gained a `--design da --da N` switch that only swaps the instantiated module in a temporary testbench copy.
Golden model bit for bit on 5 random jobs, genesis nonce 2083236893 found exactly, start nonce = winning nonce, II=1 and
0xFFFFFFFF→0 wrap, job change while run=0 and restart at nonce_start: **all PASS** for DA = 0, 1, 3 at RPS = 1, 2 and DA=1 at RPS=3
(0 mismatches; 1,380 outputs at RPS=1, 1,680 at RPS=2). CI: DA=0 RPS 2, DA=1 RPS 1/2/3, DA=3 RPS 2, plus `verilator --lint-only` of the new file.
Mutation check (scratch copy): changing the hash-2 initial DHKW constant by one bit → 1,680/1,680 mismatches, genesis not found.
Not done: formal equivalence (SymbiYosys) of DA=1/3 against DA=0.

## PPA

### 4-stage slice (`eda/exp-da1/slice_da.sv`, rounds 20.., `eda/exp-da1/run_slice.sh`)
Delay and area from the same ABC run (`strash; map -D; buffer; topo; stime`), plus FF area (3,872 × dfxtp_1).
Label **SYNTH:sky130** (no wires). Best (max-speed) point of a -D sweep (RPS=2: 2000…8500 ps, RPS=1: 2000…5000 ps); raw rows `eda/exp-da1/slice_results.txt`.

| RPS | DA | Delay | Area | Area × delay |
|---|---|---|---|---|
| 2 | 0 | 8,529 ps | 241,399 µm² | 1.00 |
| 2 | 1 | 6,459 ps (−24.3 %) | 269,265 µm² (+11.5 %) | 0.845 |
| 2 | 3 | 6,660 ps (−21.9 %) | 264,636 µm² (+9.6 %) | 0.856 |
| 1 | 0 | 3,845 ps | 180,962 µm² | 1.00 |
| 1 | 1 | 3,247 ps (−15.6 %) | 194,948 µm² (+7.7 %) | 0.910 |
| 1 | 3 | 3,720 ps (−3.3 %) | 191,675 µm² (+5.9 %) | 1.025 |

Finding: at RPS=2 most of the gain comes from **not sharing T1** (flat sums, DA=3), not from the pre-addition of D.
At RPS=1 the pre-addition matters (DA=1 −15.6 % vs DA=3 −3.3 %).
ABC `buffer` failed once ("node has no fanout", RPS=2 DA=1 at -D 5000; same ABC bug as EXP-JC1); other -D values worked.

### Full miner, RPS=2 — same flow, same machine, one job at a time
Area: Yosys `abc -D 5000` + `stat`; fmax: separate ABC timing run (`run_synth_sky130.py --design miner_da`, method as EXP-0011/AB1).
Power: `synth/power/synth_netlist.ys` + vectorless OpenSTA (`synth/power/sta_power.tcl`, ORFS Docker), 5 ns clock.
Label **SYNTH:sky130** (no wires, ideal clock, no clock tree). Logs and JSON: `eda/exp-da1/logs/`, `eda/exp-da1/sta/`.

| | DA=0 (baseline) | DA=1 | DA=3 |
|---|---|---|---|
| Cell area | 2.0225 mm² | 2.2998 mm² (+13.7 %) | 2.2325 mm² (+10.4 %) |
| fmax (ABC) | 117.6 MHz | 141.5 MHz (+20.3 %) | 140.7 MHz (+19.6 %) |
| Hashes/s per mm² | 58.1 M | 61.5 M (**+5.8 %**) | 63.0 M (**+8.4 %**) |
| Power act 0.10 / 0.25 / 0.50 | 0.414 / 0.549 / 0.774 W | 0.430 / 0.590 / 0.856 W | 0.426 / 0.580 / 0.836 W |
| Energy/cycle, act 0.25 | 2.75 nJ | 2.95 nJ (**+7.5 %**) | 2.90 nJ (**+5.6 %**) |

Energy/cycle change at act 0.10 / 0.50: DA=1 +3.9 % / +10.6 %, DA=3 +2.9 % / +8.0 %. Vectorless power: every net gets the
same activity, so the extra adder logic is charged at full activity (caveat as in EXP-JC1; ARGE-M2 trace-based power is pending).

**ABC noise.** The same baseline logic gave 121.6 MHz (`sha256d_miner`, EXP-0011) and 125.7 MHz (`sha256d_miner_ab` N=1, EXP-AB1)
in earlier runs, against 117.6 MHz here. Against those runs the density gain is DA=3 +5.2 % / +2.0 %, DA=1 +2.7 % / −0.4 %.
The +8.4 % above is the same-run comparison; against the baseline spread alone DA=3 is +2 … +8 %. Each DA variant had only one
ABC run, and its own noise (about ±3.5 % going by the baseline spread) is unmeasured, so the true band is **wider than +2 … +8 %**.

### Why the slice gain shrinks in the full miner (diagnosis, open; all numbers SYNTH:sky130)
- The slice baseline (8,529 ps) equals the full baseline (8,502 ps): the round path limits the baseline.
- DA=3 / DA=1 full delays (7,108 / 7,068 ps) are 0.45 / 0.61 ns above their slice delays (6,660 / 6,459 ps). **Hypothesis**: another
  path limits them. Caveat: this gap is within the ABC run-to-run spread of the same baseline logic (7,955–8,502 ps, 0.55 ns), so
  it may be noise.
- ABC `stime -p` on the full DA=3 netlist (`eda/exp-da1/logs/abc_stime_path_da3.txt`) prints a path with repeated `pi` entries and
  Df resets mid-path, so it is not one continuous path; the start point (`pi259`, mapped to `mid[224]` by an unverified BLIF-order
  assumption) and the end point are both unreliable. A `mid` → d1 path is also implausible at 7.1 ns, and `mid` is a job constant
  (static while run=1, a false/multicycle path in a real flow). Not used as evidence.
- OpenSTA on the unbuffered Yosys netlist (location only, absolute delays meaningless; `eda/exp-da1/sta/sta_cp_da3.log`, cell→net
  names in `eda/exp-da1/sta/endpoints_da3.txt`) puts the worst reg→reg path from `ha[3].st_q[108]` (e register) through
  `ha[4].r.ne[31]` to `ha[4].st_q[127]`, i.e. the **e-update of a hash-1 round** (also `ha[19]`). This points to the round path, not
  a junction path.
- Only buffered STA / PNR with named endpoints (and `mid` constrained as static) decides where the full-chip limit is.

## Ar-Ge masası #2 (ChatGPT → Perplexity → Gemini, 0.028 $)
Question and results: `ai-saasavran` repo, branch `tartisma`, `tartisma/sonuc/2026-11-28-1048-sha-256d-madenci-pipeline-inda-intel-tur.md`
(only formulas and measured numbers were sent; no RTL/SVIR/code). Consensus: do not transfer the slice gain to the full chip;
locate the full-chip critical path first, then race DA=3 vs DA=1 in PNR with the same constraints (several seeds).
No model could verify the patent's "deferred A" mechanism or an area cost from the patent text (no quote fabricated).
Suggested follow-up: share `Σ1 + Ch` between the e and a sums in carry-save form to cut the area increase (hypothesis, no measured source).

## Verdict
FUNCTIONAL. Against the pre-set rule:
- hashes/s/mm² ≥ +5 % (SYNTH:sky130): DA=3 +8.4 % same-run, +2 … +8 % across baseline runs (band wider with variant noise) →
  **borderline** (not robust to ABC noise); DA=1 +5.8 % same-run, −0.4 … +5.8 % → **not met robustly**.
- energy/cycle ≤ +5 % (SYNTH:sky130, act 0.25, vectorless): DA=3 +5.6 % (3-significant-figure power → +5.46 … +5.83 %), DA=1 +7.5 %
  → **not met** (DA=3 marginally).
- PNR slice fmax ≥ +8 %: **measured: no** (needs PNR).

Status: **not kept (candidate, not counted as kept)** — superseded by the EXP-DA1b traced-power update below: **REJECTED**. Recorded in design memory as a near-miss: big slice gain, small full-chip gain,
energy slightly over the limit. Best variant: DA=3 (flat sums; not pre-registered), not the patent's pre-addition, at RPS=2.
Next options (in order): (1) area/energy-reducing variant (shared `Σ1 + Ch` carry-save, DA=3 at RPS=1 vs DA=1),
(2) find the real full-chip limit with buffered STA / PNR (junction path is unconfirmed; STA points to the round e-path), (3) PNR of DA=3 vs DA=0 only together with trace-based power (ARGE-M2).
Novelty: none claimed (technique from Intel US10755242 and standard adder-tree flattening).

## EXP-DA1b update (2026-11-28, later): traced power — energy criterion clearly NOT met
Origin: the vectorless power above charges every net the same activity (ADR-009 now requires traced activity for headline
energy). Flow: ARGE-M2 (`eda/trace-power/`, used unchanged) on the same three RPS=2 netlists (`eda/exp-da1/sta/net_da{0,1,3}.ys`),
driver `eda/exp-da1/trace/run_trace.sh`. Gate-level Icarus simulation, genesis-header nonce scan from 2083236693, fill 200,
VCD window 150 cycles, OpenSTA `read_vcd` with the pinned ORFS image. Zero-delay simulation: **glitches not included**.
Label **SYNTH:sky130** (no wires, ideal clock, no clock tree), power at the 5 ns clock = energy per hash (1 hash/cycle, II=1).

Gate-level netlist check: DA=0, DA=1, DA=3 each 286 consecutive nonces, nonce + H7 vs golden: 0 wrong, `found` set only for the
genesis nonce (**FUNCTIONAL at gate level** on this window). All pins annotated (0 unannotated) in all three runs.

| SYNTH:sky130, traced | DA=0 | DA=1 | DA=3 |
|---|---|---|---|
| Total power @5 ns | 0.748 W | 0.824 W | 0.805 W |
| Energy per hash | 3.74 nJ | 4.12 nJ (**+10.2 %**) | 4.03 nJ (**+7.6 %**) |
| Sequential / combinational | 0.457 / 0.290 W | 0.463 / 0.362 W | 0.461 / 0.344 W |
| Combinational change | — | +24.8 % | +18.6 % |
| Mean signal activity (VCD) | 0.425 | 0.427 | 0.427 |

DA=0 here (0.748 W) agrees with ARGE-M2's `sha256d_miner` RPS=2 run (0.750 W, same flow, separate synthesis).
Logs: `eda/exp-da1/trace/` (gate_sim_*, sta_trace_*, activity_*). Traced power is higher than vectorless 0.25 for all three
(×1.36 / ×1.40 / ×1.39), and the DA penalty grows (vectorless +5.6 / +7.5 % → traced +7.6 / +10.2 %). This is consistent with
the extra adder logic toggling near the datapath mean (~0.43) rather than at 0.25 (inferred from the whole-design mean, which is
the same for all three; the new cells were not measured on their own). Glitch power (not included) grows with logic depth
and adder count, so the real penalty is unlikely to be smaller (hypothesis, measured: no).

**Updated verdict:** energy/cycle ≤ +5 % is **not met** for either variant (+7.6 % / +10.2 % traced). Combined with the borderline
density gain, **EXP-DA1 is REJECTED** for RPS=2 in its current form (DA=1 and DA=3). Energy per hash is the project's primary
J/TH axis. (Judgement, not a result: whether the +8 % density / +7.6 % energy point is Pareto-dominated by another measured
design was not checked under the same traced flow.) The window is one workload sample (150 cycles of the genesis job), the same
for all variants and for ARGE-M2.
What would revive it: an arithmetic form that keeps the shorter path without the extra adder tree (e.g. shared `Σ1 + Ch`
carry-save, or applying it only where the round path is critical), measured with traced power from the start.

Audit: `docs/audits/2026-11-28-EXP-DA1.md` (EXP-DA1b section: see the audit's round 3; earlier: round 1: changes required; round 2: approved with changes; the fixes are listed in the audit file).

## Reproduce
```
python3 sha256-virtual-asic/tests/run_miner_tests.py --design da --da 3 --rps 2        # FUNCTIONAL
bash eda/exp-da1/run_slice.sh 2 3 3000                                                 # slice
python3 sha256-virtual-asic/synth/run_synth_sky130.py --design miner_da --unroll 3 --set RPS=2 --tag _rps2_da3_d5000 --target-ps 5000
yosys -q -s eda/exp-da1/sta/net_da3.ys                                                # netlist (also net_da0.ys, net_da1.ys)
docker run --rm -v $PWD:/w -w /w -e NET=eda/exp-da1/sta/net_da3.v openroad/orfs:latest \
  /OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad -exit sha256-virtual-asic/synth/power/sta_power.tcl   # power
#   same with eda/exp-da1/sta/sta_cp.tcl for path locations
bash eda/exp-da1/trace/run_trace.sh <netlist dir> "3 0 1"   # EXP-DA1b traced power; netlists from eda/exp-da1/sta/net_da{0,1,3}.ys
#   (not committed; this run used /tmp/da1_netlists)
# ABC path printout: yosys (synth -flatten; dffunmap; write_blif -gates t.blif), then
#   yosys-abc -c "read_lib -w <lib>; read_blif t.blif; strash; map -D 5000; buffer; topo; stime -p"
```
`--unroll` carries the DA value for `--design miner_da`. Run one full synthesis at a time (8 GB machine).
Process note: one early full run was discarded and restarted because the RTL file was briefly edited (mutation check) while
the run could have been reading it; all numbers above come from the clean rerun (RTL md5 64c9110a…).
