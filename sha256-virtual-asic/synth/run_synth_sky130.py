"""Yosys + ABC synthesis of each UNROLL variant onto the SkyWater sky130_fd_sc_hd library.

Label: SYNTH:sky130 (corner tt_025C_1v80). Area = sum of standard-cell areas (um2), no
placement utilisation, no wires. Delay = ABC static timing of the mapped logic (ps), no
placement, routing, clock tree or parasitics. fmax_est = 1 / delay. These are estimates,
useful to compare SAVRAN variants with each other; they are not silicon measurements.
Writes runs/synth_sky130.json.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RTL = os.path.join(ROOT, "rtl", "sha256_core.sv")
RTL_PIPE = os.path.join(ROOT, "rtl", "sha256_pipe.sv")
DESIGNS = {"core": (RTL, "sha256_core", "UNROLL"), "pipe": (RTL_PIPE, "sha256_pipe", "STAGES"),
           "pipe_pc": (os.path.join(ROOT, "rtl", "sha256_pipe_pc.sv"), "sha256_pipe_pc", "STAGES"),
           "pipe_csa": (os.path.join(ROOT, "rtl", "sha256_pipe_csa.sv"), "sha256_pipe_csa", "STAGES"),
           "miner": (os.path.join(ROOT, "rtl", "sha256d_miner.sv"), "sha256d_miner", "RPS"),
           "ha_wchain": (os.path.join(ROOT, "rtl", "ablation", "ha_wchain.sv"), "ha_wchain", "RPS")}
CORNER = "tt_025C_1v80"
LIB_URL = ("https://raw.githubusercontent.com/The-OpenROAD-Project/OpenROAD-flow-scripts/master/"
           f"flow/platforms/sky130hd/lib/sky130_fd_sc_hd__{CORNER}.lib")
LIB = os.path.join(os.path.expanduser("~"), ".cache", "savran", f"sky130_fd_sc_hd__{CORNER}.lib")


def ensure_lib() -> str:
    if not os.path.exists(LIB) or os.path.getsize(LIB) < 1_000_000:
        os.makedirs(os.path.dirname(LIB), exist_ok=True)
        urllib.request.urlretrieve(LIB_URL, LIB)
    return LIB


def synth(unroll: int, lib: str, target_ps: int, design: str = "core") -> dict:
    rtl, top, pname = DESIGNS[design]
    with tempfile.TemporaryDirectory() as work:
        script = os.path.join(work, "s.ys")
        with open(script, "w") as fh:
            fh.write(
                f"read_verilog -sv {rtl}\n"
                f"chparam -set {pname} {unroll} {top}\n"
                f"synth -top {top} -flatten\n"
                f"dfflibmap -liberty {lib}\n"
                f"abc -liberty {lib} -D {target_ps}\n"
                "opt_clean\n"
                f"tee -o stat.txt stat -liberty {lib}\n"
            )
        subprocess.run(["yosys", "-q", "-s", script], cwd=work,
                       capture_output=True, text=True, check=True)
        stat = open(os.path.join(work, "stat.txt")).read()
        # Timing: register-to-register logic delay. Flip-flops become latch boundaries in BLIF,
        # ABC maps the logic to sky130 cells, buffers high fanout, and runs static timing.
        tscript = os.path.join(work, "t.ys")
        with open(tscript, "w") as fh:
            fh.write(
                f"read_verilog -sv {rtl}\n"
                f"chparam -set {pname} {unroll} {top}\n"
                f"synth -top {top} -flatten\n"
                "dffunmap\n"
                "write_blif -gates t.blif\n"
            )
        subprocess.run(["yosys", "-q", "-s", tscript], cwd=work,
                       capture_output=True, text=True, check=True)
        abc = subprocess.run(
            ["yosys-abc", "-c",
             f"read_lib -w {lib}; read_blif t.blif; strash; map -D {target_ps}; buffer; topo; stime"],
            cwd=work, capture_output=True, text=True, timeout=3000)
        clean = re.sub(r"\x1b\[[0-9;]*m", "", abc.stdout)
    area = float(re.findall(r"Chip area for module .*:\s+([\d.]+)\s*$", stat, re.M)[-1])
    cells = int(re.findall(r"Number of cells:\s+(\d+)", stat)[-1])
    ff_cells = sum(int(n) for n in re.findall(r"sky130_fd_sc_hd__df\w+\s+(\d+)", stat)) or \
        sum(int(n) for n in re.findall(r"^\s+(\d+)\s+\S+\s+.*sky130_fd_sc_hd__df\w+\s*$", stat, re.M))
    delays = [float(d) for d in re.findall(r"Delay =\s*([\d.]+)\s*ps", clean)]
    delay_ps = delays[-1] if delays else None
    # measured in SIM: core = one load cycle + 64/UNROLL round cycles; pipe = 1 per cycle (throughput)
    cycles = 1 if design.startswith("pipe") else 64 // unroll + 1
    fmax_mhz = 1e6 / delay_ps if delay_ps else None
    hps = fmax_mhz * 1e6 / cycles if fmax_mhz else None  # compressions per second, one core
    return {
        "design": top,
        "params": {pname: unroll},
        "pdk": "sky130_fd_sc_hd",
        "corner": CORNER,
        "cells": cells,
        "ff_cells": ff_cells,
        "area_um2": area,
        "logic_delay_ps": delay_ps,
        "fmax_est_mhz": fmax_mhz,
        "cycles_per_compression_SIM": cycles,
        "compressions_per_s_est": hps,
        "compressions_per_s_per_mm2_est": hps / (area / 1e6) if hps else None,
        "label": "SYNTH:sky130",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--unroll", default="1,2,4,8,16")
    ap.add_argument("--target-ps", type=int, default=5000)
    ap.add_argument("--design", choices=list(DESIGNS), default="core")
    args = ap.parse_args()
    lib = ensure_lib()
    results = [synth(int(u), lib, args.target_ps, args.design) for u in args.unroll.split(",")]
    os.makedirs(os.path.join(ROOT, "..", "runs"), exist_ok=True)
    with open(os.path.join(ROOT, "..", "runs", f"synth_sky130_{args.design}.json"), "w") as fh:
        json.dump(results, fh, indent=2)
    for r in results:
        print(f"{list(r['params'].items())[0]}  area={r['area_um2']:>10.0f} um2  "
              f"delay={r['logic_delay_ps']} ps  fmax~{r['fmax_est_mhz'] and round(r['fmax_est_mhz'],1)} MHz  "
              f"comp/s/mm2~{r['compressions_per_s_per_mm2_est'] and round(r['compressions_per_s_per_mm2_est'])}  "
              f"[{r['label']}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
