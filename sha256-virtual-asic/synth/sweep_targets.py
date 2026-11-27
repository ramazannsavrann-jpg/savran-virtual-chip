"""Audit follow-up for EXP-0005: sweep ABC delay targets, area and delay from ONE netlist.

For each design: Yosys synth once -> BLIF (flip-flops as latch boundaries). For each -D target, ABC maps
to sky130_fd_sc_hd, buffers, and reports Area and Delay of that same mapped netlist. Flip-flop area is
added as (number of flip-flops x sky130_fd_sc_hd__dfxtp_1 area); flip-flop timing is added as a fixed
clk-to-q + setup allowance (FF_OVERHEAD_PS, an assumption, stated in every record).
Label: SYNTH:sky130. Writes runs/sweep_<design>_S<stages>.json.
Usage: python3 sweep_targets.py --design pipe_pc --stages 64 --targets 3000,5000,8000,12000
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_synth_sky130 as rs  # noqa: E402

DFF_AREA_UM2 = 20.019   # sky130_fd_sc_hd__dfxtp_1 (from the liberty file)
FF_OVERHEAD_PS = 450    # assumed clk-to-q + setup allowance (auditor estimate)


def dff_area(lib: str) -> float:
    txt = open(lib).read()
    m = re.search(r'cell\s*\(\s*"?sky130_fd_sc_hd__dfxtp_1"?\s*\)\s*\{[^}]*?area\s*:\s*([\d.]+)', txt, re.S)
    return float(m.group(1)) if m else DFF_AREA_UM2


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--design", default="pipe_pc")
    ap.add_argument("--stages", type=int, default=64)
    ap.add_argument("--targets", default="3000,5000,8000,12000")
    args = ap.parse_args()
    lib = rs.ensure_lib()
    ffa = dff_area(lib)
    rtl, top, pname = rs.DESIGNS[args.design]
    out = []
    with tempfile.TemporaryDirectory() as work:
        with open(os.path.join(work, "t.ys"), "w") as fh:
            fh.write(f"read_verilog -sv {rtl}\nchparam -set {pname} {args.stages} {top}\n"
                     f"synth -top {top} -flatten\ndffunmap\ntee -o stat.txt stat\nwrite_blif -gates t.blif\n")
        subprocess.run(["yosys", "-q", "-s", "t.ys"], cwd=work, check=True, capture_output=True)
        stat = open(os.path.join(work, "stat.txt")).read()
        ffs = sum(int(n) for n in re.findall(r"\$_DFF\w*_\s+(\d+)", stat))
        for d in (int(x) for x in args.targets.split(",")):
            abc = subprocess.run(["yosys-abc", "-c",
                                  f"read_lib -w {lib}; read_blif t.blif; strash; map -D {d}; buffer; topo; stime"],
                                 cwd=work, capture_output=True, text=True, timeout=3000)
            clean = re.sub(r"\x1b\[[0-9;]*m", "", abc.stdout)
            area_logic = float(re.findall(r"Area\s*=\s*([\d.]+)", clean)[-1])
            delay = float(re.findall(r"Delay\s*=\s*([\d.]+)\s*ps", clean)[-1])
            area = area_logic + ffs * ffa
            period = delay + FF_OVERHEAD_PS
            comp_s = 1e12 / period  # 1 compression per cycle (pipelined)
            rec = {"design": top, "stages": args.stages, "target_ps": d, "ffs": ffs,
                   "area_logic_um2": area_logic, "area_total_um2": area, "logic_delay_ps": delay,
                   "ff_overhead_ps_assumed": FF_OVERHEAD_PS, "period_ps": period,
                   "fmax_est_mhz": 1e6 / period, "compressions_per_s_per_mm2_est": comp_s / (area / 1e6),
                   "label": "SYNTH:sky130", "corner": rs.CORNER, "one_netlist": True}
            out.append(rec)
            print(f"{top} S{args.stages} D={d}: area={area:,.0f} um2 delay={delay:.0f}+{FF_OVERHEAD_PS} ps "
                  f"-> {rec['compressions_per_s_per_mm2_est']/1e6:.1f} M/mm2 [SYNTH:sky130]", flush=True)
    os.makedirs(os.path.join(rs.ROOT, "..", "runs"), exist_ok=True)
    path = os.path.join(rs.ROOT, "..", "runs", f"sweep_{args.design}_S{args.stages}.json")
    old = json.load(open(path)) if os.path.exists(path) else []
    merged = {r["target_ps"]: r for r in old}
    merged.update({r["target_ps"]: r for r in out})
    with open(path, "w") as fh:
        json.dump([merged[k] for k in sorted(merged)], fh, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
