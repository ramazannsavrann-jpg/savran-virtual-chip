# EXP-AB1-TP — AsicBoost miner (RPS=2): traced energy per hash

Date: 2026-11-28. Follow-up of EXP-AB1 (`docs/benchmarks/2026-11-28-exp-ab1-asicboost-miner.md`, density +10.5 % N=2 / +16.4 % N=4,
SYNTH:sky130), whose energy was never measured. ADR-009 asks for traced activity for headline energy (ARGE-M2).
Question: does sharing the hash-1 W chain also cut energy per hash, before cloud money is spent on AB1 PNR?

## Method (ARGE-M2, unchanged flow, new driver for N lanes)
- Netlist: `eda/exp-ab1-tp/net_ab.ys` = the same steps as `synth/power/synth_netlist.ys` (Yosys 0.33, ABC -D 5000), on
  `sha256d_miner_ab #(N, RPS=2)` (N=2). Not committed (~120 MB); area log `eda/exp-ab1-tp/stat_ab_n2.txt`.
- Gate-level Icarus simulation (`eda/exp-ab1-tp/run_trace_ab.py`, `tb_gate_ab.sv`, cell models and wrapper script from
  `eda/trace-power/`): lane 0 = Bitcoin genesis header (version 1), lane 1 = the same header with version 0x20000000;
  nonce scan from 2083236693, fill 200, VCD window 150 cycles — the same defaults as ARGE-M2 and EXP-DA1b.
- OpenSTA `read_vcd` with `eda/trace-power/trace_power.tcl`, pinned ORFS image `openroad/orfs@sha256:b7be8a1b…`, 5 ns clock.
- Label **SYNTH:sky130** (no wires, ideal clock, no clock tree, tt 1.80 V). Zero-delay simulation: **glitches not included**.
- Baseline (N=1): the DA=0 netlist of EXP-DA1b (`sha256d_miner_da` DA=0 = `sha256d_miner` arithmetic), same flow, same window:
  0.748 W (ARGE-M2's own `sha256d_miner` RPS=2 run: 0.750 W).

## Correctness — FUNCTIONAL at gate level (N=2)
286 consecutive nonces × 2 lanes = 572 lane outputs, H7 vs golden: 0 wrong, no nonce gaps (II=1), `found` set only for lane 0 at
the genesis nonce (log `eda/exp-ab1-tp/gate_sim_ab_n2.log`, rows `results_ab_n2.txt`). All 0 pins unannotated.

## Result (SYNTH:sky130, traced, 5 ns clock)
| | N=1 (baseline) | N=2 measured | N=4 derived (not measured) |
|---|---|---|---|
| Hashes per clock | 1 | 2 | 4 |
| Total power | 0.748 W | 1.34 W | 2.52 W |
| Sequential / combinational | 0.457 / 0.290 W | 0.785 / 0.556 W | — |
| **Energy per hash** | 3.74 nJ | **3.35 nJ (−10.4 %)** | 3.16 nJ (−15.6 %) |
| Cell area per hash (baseline: DA=0 power netlist) | 2.023 mm² | 1.843 mm² (−8.9 %) | 1.748 mm² (`stat_ab_n4.txt`, = EXP-AB1) |
| Mean signal activity (VCD) | 0.425 | 0.426 | — |

- N=2 rounding bound (3-significant-figure power): −10.0 … −10.8 %.
- Area per hash vs EXP-AB1's own same-run N=1 (2.035 mm²) is −9.5 %; this table uses the DA=0 power netlist (2.023 mm²) as baseline.
- **N=4 is derived, not measured**: a two-point model P(N) = S + N·L from the measured N=1 and N=2 (S = 0.156 W shared, L = 0.592 W
  per lane), assuming the shared part does not grow with N and each lane adds the same power (no extra buffering/fanout on the
  shared W chain). P(4) = 3·P(2) − 2·P(1), so the rounding of P(2) alone gives ±0.016 W → **−15.1 … −16.2 %**. The fit mixes two
  netlists: P(1) is `sha256d_miner_da` DA=0, not `sha256d_miner_ab` N=1 (equal area within 0.3 % in EXP-AB1; power not compared).
  Cross-check: S/P(1) = 20.9 % shared power vs the W chain's ≈ 18.6 % area share at RPS=2 (EXP-AB1 ablation) — consistent. The N=4 gate-level simulation was started but the Icarus compile of
  ~800k cells swapped on the 8 GB machine and did not finish in 30 min (stopped; log kept outside the repo).
  Area per hash N=4 is from EXP-AB1 (same flow), only power is derived.
- Vectorless 0.25 for N=2: 0.966 W (traced ÷ vectorless ×1.39, same ratio as the single miner).

## Verdict
EXP-AB1's density gain comes **with** an energy gain, not at its cost: traced energy per hash −10.4 % at N=2 (measured) and about
−16 % at N=4 (derived, −15.1 … −16.2 %). It is the first among the recorded experiments in this series to improve both axes at once, in synthesis (SYNTH:sky130), at RPS=2
(compare EXP-DA1: +8 % density, +7.6 % energy, rejected). It strengthens the case for the AB1 PNR (cloud, other chat:
KAYIT "EXP-AB1 PNR"), which must confirm both gains with wires and a clock tree (EXP-0010: synthesis was optimistic vs PNR).
Not a superiority claim against other chips. Novelty: none (overt AsicBoost, BIP 310, Hanke 2016).

## Reproduce
```
sed "s#LIBPATH#$HOME/.cache/savran/sky130_fd_sc_hd__tt_025C_1v80.lib#g; s#NVAL#2#g" eda/exp-ab1-tp/net_ab.ys > /tmp/ab.ys
mkdir -p /tmp/ab1tp && yosys -q -s /tmp/ab.ys                        # ~15 min, writes /tmp/ab1tp/net_ab_n2.v
python3 eda/exp-ab1-tp/run_trace_ab.py --net /tmp/ab1tp/net_ab_n2.v --n 2 --tag ab_n2   # ~35 min (needs eda/trace-power/out/cells_sim.v,
                                                                    #  made by eda/trace-power/reproduce.sh)
docker run --rm -v $PWD:/w -v /tmp/ab1tp:/tmp/ab1tp -w /w -e NET=/tmp/ab1tp/net_ab_n2.v -e VCD=/tmp/ab1tp/sim_ab_n2/trace.vcd \
  -e SCOPE=tb_gate/dut/u openroad/orfs@sha256:b7be8a1b7be792eface91b4df4a737bee93ec15136a77a03ed0bdf1416905510 \
  /OpenROAD-flow-scripts/tools/install/OpenROAD/bin/openroad -exit eda/trace-power/trace_power.tcl
```
N=1 baseline: `bash eda/exp-da1/trace/run_trace.sh <netlist dir> "0"` with the netlist from `eda/exp-da1/sta/net_da0.ys`.
`eda/exp-ab1-tp/stat_ab_n4.txt` is the area log of the N=4 netlist (made with `NVAL#4`); its gate-level run did not fit in memory.
N=4 needs more than 8 GB RAM for the gate-level compile (GitHub Actions or a cloud machine).
