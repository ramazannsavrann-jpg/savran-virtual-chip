"""Cost models for generated designs (labels follow ADR-009 / CLAUDE.md evidence rules).

sky130  : Yosys 0.33 generic synthesis + ABC map/stime on sky130_fd_sc_hd tt_025C_1v80; area = ABC-mapped
          combinational cells + flip-flops counted as dfxtp_1. Coefficient banks are replaced by a registered
          stub (registered SRAM model, zero access time) whose own area is subtracted, so `logic_um2` is
          logic only, as in the literature (logic kGE + SRAM reported separately).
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
import run_synth_sky130 as rs  # noqa: E402  (reuses the project's liberty download; the URL is not pinned to a
#                                       commit, so the engine records the file's sha256 in every design record)

NAND2_UM2 = 3.7536
DFF_UM2 = 20.0192  # sky130_fd_sc_hd__dfxtp_1
TIMEOUT = 3600  # seconds per Yosys/ABC call; the engine lowers it and records timeouts as failures
BANK_RE = re.compile(r"module ntt_bank .*?endmodule\n", re.S)
STUB = """module ntt_bank #(parameter AW = 6, parameter W = 1) (input clk, input [W-1:0] we, input [AW-1:0] waddr,
    input [12*W-1:0] wdata, input [AW-1:0] raddr, output reg [12*W-1:0] rdata);
  always @(posedge clk) rdata <= wdata ^ {(12*W){(^raddr) ^ (^waddr) ^ (^we)}};
endmodule
"""
BLACKBOX = """(* blackbox *) module ntt_bank #(parameter AW = 6, parameter W = 1) (input clk, input [W-1:0] we,
    input [AW-1:0] waddr, input [12*W-1:0] wdata, input [AW-1:0] raddr, output [12*W-1:0] rdata);
endmodule
"""


def _yosys(script, work):
    for attempt in range(2):
        r = subprocess.run(["yosys", "-q", "-s", script], cwd=work, capture_output=True, text=True, timeout=TIMEOUT)
        if r.returncode == 0:
            return
        if r.returncode > 0:
            break  # a real Yosys error: do not retry
        # negative return code = Yosys was killed by a signal (e.g. an outside kill or the OOM killer):
        # retry once, then report it as such
    raise RuntimeError(f"yosys failed (rc={r.returncode}): " + ((r.stderr or "") + (r.stdout or ""))[-600:])


def _abc_area_delay(src, top, params="", target_ps=5000):
    """One Yosys run (generic synthesis, flops kept as BLIF latches) + ABC mapping/STA on sky130.
    Returns (combinational area um2, flip-flop count, delay ps)."""
    lib = rs.ensure_lib()
    with tempfile.TemporaryDirectory() as w:
        open(os.path.join(w, "d.v"), "w").write(src)
        open(os.path.join(w, "s.ys"), "w").write(
            f"read_verilog d.v\n{params}hierarchy -top {top}\nsynth -top {top} -flatten\n"
            f"memory_map\nopt\ndffunmap\nwrite_blif -gates t.blif\n")
        _yosys("s.ys", w)
        nff = sum(1 for ln in open(os.path.join(w, "t.blif")) if ln.startswith(".latch"))
        abc = subprocess.run(["yosys-abc", "-c", f"read_lib -w {lib}; read_blif t.blif; strash; "
                              f"map -D {target_ps}; topo; stime"], cwd=w, capture_output=True, text=True,
                             timeout=TIMEOUT)
    clean = re.sub(r"\x1b\[[0-9;]*m", "", abc.stdout)
    areas = [float(a) for a in re.findall(r"Area =\s*([\d.]+)", clean)]
    delays = [float(d) for d in re.findall(r"Delay =\s*([\d.]+)\s*ps", clean)]
    if not areas:
        raise RuntimeError("ABC produced no area: " + (abc.stdout + abc.stderr)[-400:])
    return areas[-1], nff, (delays[-1] if delays else None)


@functools.lru_cache(maxsize=None)
def _bank_area(kind, aw, W):
    from gen_ntt import BANK_MODULE
    src = STUB if kind == "stub" else BANK_MODULE
    comb, nff, _ = _abc_area_delay(src, "ntt_bank", f"chparam -set AW {aw} -set W {W} ntt_bank\n")
    return comb + nff * DFF_UM2


def sky130(verilog, nbanks, aw, W=1, target_ps=5000):
    src = BANK_RE.sub(STUB, verilog, count=1)
    comb, nff, delay = _abc_area_delay(src, "ntt_top", target_ps=target_ps)
    total = comb + nff * DFF_UM2
    logic = total - nbanks * _bank_area("stub", aw, W) if nbanks else total
    storage = nbanks * _bank_area("real", aw, W) if nbanks else 0.0
    return {"logic_um2": round(logic, 1), "logic_kGE": round(logic / NAND2_UM2 / 1000, 3),
            "logic_ff": nff - nbanks * 12 * W, "delay_ps": delay, "fmax_est_mhz": 1e6 / delay if delay else None,
            "storage_ff_um2": round(storage, 1), "storage_ff_kGE": round(storage / NAND2_UM2 / 1000, 3),
            "label": "SYNTH:sky130 (tt_025C_1v80; Yosys 0.33 generic synthesis + ABC map/stime; flops as dfxtp_1; "
                     "no buffering, placement or wires)"}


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
    lutram = sum(v for k, v in cnt.items() if k.startswith("RAM") and not k.startswith("RAMB"))
    bram = sum(v for k, v in cnt.items() if k.startswith("RAMB"))
    return {"lut": lut, "ff": ff, "dsp": dsp, "carry4": cnt.get("CARRY4", 0), "lutram_cells": lutram,
            "bram_tiles": bram,
            "label": "SYNTH:xc7-yosys (Yosys 0.33 synth_xilinx, banks black-boxed, no place/route, fmax not measured)"}
