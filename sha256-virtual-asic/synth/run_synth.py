"""Generic Yosys synthesis for each UNROLL variant (no PDK yet).

Label: SYNTH:generic - technology-independent cell counts, useful ONLY for relative comparison
between SAVRAN variants. Not area in um2, not timing, not comparable to any real chip.
Writes runs/synth_results.json.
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
ROOT = os.path.dirname(HERE)
RTL = os.path.join(ROOT, "rtl", "sha256_core.sv")


def synth(unroll: int) -> dict:
    with tempfile.TemporaryDirectory() as work:
        script = os.path.join(work, "s.ys")
        with open(script, "w") as fh:
            fh.write(
                f"read_verilog -sv {RTL}\n"
                f"chparam -set UNROLL {unroll} sha256_core\n"
                "synth -top sha256_core -flatten\n"
                "abc -g AND,NAND,OR,NOR,XOR,XNOR,MUX\n"
                "opt_clean\n"
                "tee -o stat.txt stat\n"
            )
        subprocess.run(["yosys", "-q", "-s", script], cwd=work,
                       capture_output=True, text=True, check=True)
        out = open(os.path.join(work, "stat.txt")).read()
    cells = int(re.findall(r"Number of cells:\s+(\d+)", out)[-1])
    ffs = sum(int(n) for n in re.findall(r"\$_S?DFF\w*_\s+(\d+)", out))
    return {
        "design": "sha256_core",
        "params": {"UNROLL": unroll},
        "cells_total": cells,
        "flip_flops": ffs,
        "logic_cells": cells - ffs,
        "label": "SYNTH:generic",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--unroll", default="1,2,4,8,16")
    args = ap.parse_args()
    results = [synth(int(u)) for u in args.unroll.split(",")]
    os.makedirs(os.path.join(ROOT, "..", "runs"), exist_ok=True)
    with open(os.path.join(ROOT, "..", "runs", "synth_results.json"), "w") as fh:
        json.dump(results, fh, indent=2)
    for r in results:
        print(f"UNROLL={r['params']['UNROLL']:>2}  cells={r['cells_total']:>7}  "
              f"ff={r['flip_flops']:>5}  logic={r['logic_cells']:>7}  [{r['label']}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
