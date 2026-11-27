# EXP-0009 — Miner Core v1 power baseline (vectorless)

Label: **SYNTH:sky130** (sky130_fd_sc_hd, tt_025C_1v80), vectorless OpenSTA estimate.
Correctness: design is FUNCTIONAL (EXP-0007 tests). Measured on silicon: no. PNR power: pending (EXP-0010 cloud run).

## How to reproduce

```
sed "s#LIBPATH#<path to sky130_fd_sc_hd__tt_025C_1v80.lib>#g" sha256-virtual-asic/synth/power/synth_netlist.ys > /tmp/pw.ys
yosys -q -s /tmp/pw.ys            # ~7 min, writes synth/power/out/miner_netlist.v
# OpenROAD (ORFS Docker) with the two sky130hd LEFs read before link_design, then:
#   LIB=... NET=... PERIOD=5.0 ACT=<a>  source sha256-virtual-asic/synth/power/power.tcl
```

## Results (clock 5.0 ns = 200 MHz, 1 nonce per cycle)

| Activity (all nets) | Sequential | Combinational | Total | Energy per hash | J/TH |
|---|---|---|---|---|---|
| 0.10 | 0.690 W (92%) | 0.058 W | 0.748 W | 3.74 nJ | ~3,740 |
| 0.25 | 0.765 W (84%) | 0.145 W | 0.909 W | 4.55 nJ | ~4,550 |
| 0.50 | 0.890 W (76%) | 0.289 W | 1.179 W | 5.90 nJ | ~5,900 |

Netlist: 231,871 cells, **78,595 flip-flops** (`dfxtp_1`), 2.79 mm² cell area at `abc -D 5000`.

## What is NOT in this number (all make the real number higher)
- No wire capacitance (pre-layout), no clock tree (ideal clock), no glitch power in combinational logic.
- 1.8 V nominal sky130 corner; no voltage scaling (library does not support < 1.28 V).
- Not comparable to vendor J/TH (7/5/3 nm, ~0.3–1.3 V, at the wall). Comparison only within the same flow.

## Finding
Even at activity 0.10, flip-flop power (mostly clock-pin internal energy) is ~0.65–0.69 W — it is
almost independent of data activity. **Flip-flops + clock dominate energy (76–92%).** So the top
levers for J/TH are the ones that cut flip-flop count or clock energy:
1. Fewer register stages per round (e.g. register every 2 rounds) — trade fmax for flops.
2. AsicBoost / shared W chain (EXP-AB1) — removes a large share of hash-1 schedule flops.
3. Latch-based pipeline (EXP-LAT1) — the Intel Bonanza Mine / TICA direction.
4. Remove job-constant flops (EXP-JC1, ~384 flops) — small but free.
Next: confirm the split with PNR power (clock tree included) and a VCD-based activity run.
