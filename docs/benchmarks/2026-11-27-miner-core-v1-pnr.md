# EXP-0010 — Full Miner Core v1 place-and-route (OpenROAD, sky130hd)

Label: **PNR:sky130** (OpenROAD-flow-scripts Docker image openroad/orfs@sha256:b7be8a1b…, sky130hd, tt corner).
Design: `rtl/sha256d_miner.sv` at RPS=1 (the version before the RPS parameter), FUNCTIONAL (EXP-0007 tests).
Run: Hetzner CPX62 (16 vCPU, 30 GB), 2026-11-27 18:15–20:02 UTC (1 h 47 min), exit 0. Server deleted 20:28 UTC.
Raw reports: `eda/pnr/results/miner/` (6_finish.rpt, 6_report.log, images). Config: `eda/pnr/miner/`.

## Results

| Metric | Value | Note |
|---|---|---|
| fmax | **147.4 MHz** (period_min 6.79 ns) | 5.0 ns target missed: WNS -1.79 ns, TNS -2480 ns |
| Throughput | 147.4 M nonces/s (1 nonce per clock, SIM) | |
| Standard-cell area | **3.848 mm²** | 53% utilization → core ≈ 7.26 mm² |
| Hashes/s per mm² cell area | 38.3 M | per core area: 20.3 M |
| Total power | **2.20 W** at the 5 ns SDC clock | ORFS default activity (did not converge after 50 passes) |
| Power split | Sequential 42.8%, Clock tree 28.3%, Combinational 28.9% | FF + clock = **71%** |
| Energy per hash | ≈ 11.0 nJ → **≈ 11,000 J/TH** | 2.20 W / 200 MHz; energy per cycle is roughly period-independent |
| Cells | 78,595 flip-flops, 10,302 clock buffers, 4,081 clock inverters | |
| DRC | final `5_route_drc.rpt` empty; 31 metal-spacing entries are from the iteration-5 snapshot (corrected 2026-11-28, EXP-0012 audit); final count to verify | not sign-off clean |

Worst path: `hb[17].st_q[97]` → `hb[18].st_q[254]` (one hash-2 round, the `a` update), 9.19 ns arrival including clock-tree insertion.

## Synthesis vs layout (same RTL)
SYNTH:sky130 (EXP-0007): 220.7 MHz, 3.64 mm². PNR: 147.4 MHz (-33%), 3.85 mm² cells (+6%).
Vectorless synthesis power (EXP-0009, no wires, no clock tree) said 0.75–1.18 W; layout with wires and
a 14,383-cell clock tree says 2.20 W. Synthesis numbers are optimistic by about 2×.

## What this confirms
The EXP-0009 finding holds after layout: flip-flops plus the clock tree take 71% of the power.
Cutting flip-flop count (EXP-0011 RPS, AsicBoost, latches) is the main lever for J/TH.

## Limits
- Not comparable to vendor J/TH (different process, voltage, at-the-wall). Comparison only inside this flow.
- Power uses default switching activity, not a simulation trace. DRC final count to verify. Not audited yet.
