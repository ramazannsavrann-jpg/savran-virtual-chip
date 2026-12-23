"""Cost models for generated designs (labels follow ADR-009 / CLAUDE.md evidence rules).

sky130  : Yosys 0.33 + ABC on sky130_fd_sc_hd tt_025C_1v80. Coefficient banks are replaced by a
          registered timing stub (registered SRAM model, zero access time) whose own area is subtracted,
          so `logic_um2` is logic only, as in the literature (logic kGE + SRAM reported separately).
          Delay = ABC static timing of the mapped netlist (map -D 5000; topo; stime), no buffering of
          high-fanout nets (ABC `buffer` fails on this library), no placement/wires.   Label SYNTH:sky130.
          `storage_ff_um2` = the same banks built from flip-flops (no SRAM macro in this flow).
xc7     : Yosys synth_xilinx -family xc7, banks black-boxed (BRAM/LUTRAM counted separately as banks).
          LUT/FF/DSP counts from Yosys, not Vivado; fmax not measured.  Label SYNTH:xc7-yosys.
kGE     : area / area(sky130_fd_sc_hd__nand2_1 = 3.7536 um2).
"""
from __future__ import annotations

import functools
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "sha256-virtual-asic", "synth"))
import run_synth_sky130 as rs  # noqa: E402  (reuses the project's pinned liberty download)

NAND2_UM2 = 3.7536
BANK_RE = re.compile(r"module ntt_bank .*?endmodule\n", re.S)
STUB = """module ntt_bank #(parameter AW = 6) (input clk, input we, input [AW-1:0] waddr, input [11:0] wdata,
    input [AW-1:0] raddr, output reg [11:0] rdata);
  always @(posedge clk) rdata <= wdata ^ {12{^raddr}} ^ {12{^waddr}} ^ {12{we}};
endmodule
"""
BLACKBOX = """(* blackbox *) module ntt_bank #(parameter AW = 6) (input clk, input we, input [AW-1:0] waddr,
    input [11:0] wdata, input [AW-1:0] raddr, output [11:0] rdata);
endmodule
"""
REAL_BANK = """module ntt_bank #(parameter AW = 6) (input clk, input we, input [AW-1:0] waddr, input [11:0] wdata,
    input [AW-1:0] raddr, output reg [11:0] rdata);
  reg [11:0] mem [0:(1<<AW)-1];
  always @(posedge clk) begin if (we) mem[waddr] <= wdata; rdata <= mem[raddr]; end
endmodule
"""


def _yosys(script, work, timeout=3600):
    r = subprocess.run(["yosys", "-q", "-s", script], cwd=work, capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError("yosys failed: " + (r.stderr or r.stdout)[-600:])


def _area(stat):
    return float(re.findall(r"Chip area for module .*:\s+([\d.]+)\s*$", stat, re.M)[-1])


@functools.lru_cache(maxsize=None)
def _module_area(src, top, aw):
    lib = rs.ensure_lib()
    with tempfile.TemporaryDirectory() as w:
        open(os.path.join(w, "m.v"), "w").write(src)
        open(os.path.join(w, "s.ys"), "w").write(
            f"read_verilog m.v\nchparam -set AW {aw} {top}\nsynth -top {top} -flatten\n"
            f"memory_map\nopt\ndfflibmap -liberty {lib}\nabc -liberty {lib}\nopt_clean\n"
            f"tee -o stat.txt stat -liberty {lib}\n")
        _yosys("s.ys", w)
        return _area(open(os.path.join(w, "stat.txt")).read())


def sky130(verilog, nbanks, aw, target_ps=5000):
    lib = rs.ensure_lib()
    src = BANK_RE.sub(STUB, verilog, count=1)
    with tempfile.TemporaryDirectory() as w:
        open(os.path.join(w, "d.v"), "w").write(src)
        open(os.path.join(w, "s.ys"), "w").write(
            f"read_verilog d.v\nhierarchy -top ntt_top\nsynth -top ntt_top -flatten\n"
            f"dfflibmap -liberty {lib}\nabc -liberty {lib} -D {target_ps}\nopt_clean\n"
            f"tee -o stat.txt stat -liberty {lib}\n"
            f"design -reset\nread_verilog d.v\nhierarchy -top ntt_top\nsynth -top ntt_top -flatten\n"
            f"dffunmap\nwrite_blif -gates t.blif\n")
        _yosys("s.ys", w)
        stat = open(os.path.join(w, "stat.txt")).read()
        abc = subprocess.run(["yosys-abc", "-c", f"read_lib -w {lib}; read_blif t.blif; strash; "
                              f"map -D {target_ps}; topo; stime"], cwd=w, capture_output=True, text=True,
                             timeout=3600)
        clean = re.sub(r"\x1b\[[0-9;]*m", "", abc.stdout)
    total = _area(stat)
    stub = _module_area(STUB, "ntt_bank", aw)
    logic = total - nbanks * stub
    ff = sum(int(n) for n in re.findall(r"sky130_fd_sc_hd__df\w+\s+(\d+)", stat))
    delays = [float(d) for d in re.findall(r"Delay =\s*([\d.]+)\s*ps", clean)]
    delay = delays[-1] if delays else None
    storage = nbanks * _module_area(REAL_BANK, "ntt_bank", aw)
    return {"logic_um2": round(logic, 1), "logic_kGE": round(logic / NAND2_UM2 / 1000, 3),
            "logic_ff_cells": ff - nbanks * 12, "delay_ps": delay, "fmax_est_mhz": 1e6 / delay if delay else None,
            "storage_ff_um2": round(storage, 1), "storage_ff_kGE": round(storage / NAND2_UM2 / 1000, 3),
            "label": "SYNTH:sky130 (tt_025C_1v80, Yosys 0.33 + ABC, no placement)"}


def xc7(verilog):
    src = BANK_RE.sub(BLACKBOX, verilog, count=1)
    with tempfile.TemporaryDirectory() as w:
        open(os.path.join(w, "d.v"), "w").write(src)
        open(os.path.join(w, "s.ys"), "w").write(
            "read_verilog d.v\nhierarchy -top ntt_top\nsynth_xilinx -family xc7 -top ntt_top -flatten\n"
            "tee -o stat.txt stat\n")
        _yosys("s.ys", w)
        stat = open(os.path.join(w, "stat.txt")).read()
    cnt = {m.group(2): int(m.group(1)) for m in re.finditer(r"^\s+(\d+)\s+(\S+)\s*$", stat, re.M)}
    if not cnt:  # yosys 0.33 prints "<name> <count>"
        cnt = {m.group(1): int(m.group(2)) for m in re.finditer(r"^\s+(\S+)\s+(\d+)\s*$", stat, re.M)}
    lut = sum(v for k, v in cnt.items() if re.fullmatch(r"LUT[1-6]", k))
    ff = sum(v for k, v in cnt.items() if re.fullmatch(r"FD[A-Z]*", k))
    dsp = sum(v for k, v in cnt.items() if k.startswith("DSP48"))
    lutram = sum(v for k, v in cnt.items() if k.startswith("RAM"))
    return {"lut": lut, "ff": ff, "dsp": dsp, "carry4": cnt.get("CARRY4", 0), "lutram_cells": lutram,
            "label": "SYNTH:xc7-yosys (Yosys 0.33 synth_xilinx, banks black-boxed, no place/route, fmax not measured)"}
