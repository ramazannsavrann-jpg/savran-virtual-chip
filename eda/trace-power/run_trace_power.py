"""ARGE-M2: traced switching activity for Miner Core power (ADR-009).

1. Gate-level simulation (Icarus Verilog) of a synthesized sky130 netlist, with cell models generated from the liberty
   functions (out/cells_sim.v), scanning nonces on the Bitcoin genesis header.
2. Every valid output (nonce, H7) is checked against the golden model: the netlist itself is verified (FUNCTIONAL).
3. A VCD window (pipeline full) is written for OpenSTA `read_vcd` (trace_power.tcl), which reports traced power next
   to vectorless 0.1 / 0.25. Zero-delay simulation: glitches are NOT included (stated in every result).

Usage: python3 eda/trace-power/run_trace_power.py --net eda/trace-power/out/miner_rps2.v --tag rps2 [--fill 200 --win 150]
"""
import argparse
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "sha256-virtual-asic", "tests"))
import run_miner_tests as m  # noqa: E402
import run_miner_jc_tests as jc  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--net", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--fill", type=int, default=200)
    ap.add_argument("--win", type=int, default=150)
    ap.add_argument("--period-ns", type=float, default=5.0, help="clock period; must equal the SDC clock for power")
    ap.add_argument("--start", type=int, default=jc.GENESIS_NONCE - 200)
    a = ap.parse_args()

    work = os.path.join(HERE, "out", f"sim_{a.tag}")
    os.makedirs(work, exist_ok=True)
    header = jc.genesis_header()
    mid, st3, w2, w16, w17 = m.job_words(header)
    import struct
    with open(os.path.join(work, "job.hex"), "w") as fh:
        fh.write(struct.pack(">8I", *mid).hex() + struct.pack(">8I", *st3).hex()
                 + struct.pack(">3I", w2, w16, w17).hex() + "\n")

    wrap = os.path.join(work, "wrap.v")
    with open(wrap, "w") as fh:
        subprocess.run([sys.executable, os.path.join(HERE, "make_wrapper.py"), a.net], check=True, stdout=fh)
    # Physical-only cells in a PNR netlist (tap, fill) have no liberty function: give them empty modules.
    import re
    defined = set(re.findall(r"^module (\S+?)\(", open(os.path.join(HERE, "out", "cells_sim.v")).read(), re.M))
    used = set(re.findall(r"^\s*(sky130_fd_sc_hd__\w+)\s", open(a.net).read(), re.M))
    stubs = os.path.join(work, "stubs.v")
    with open(stubs, "w") as fh:
        for c in sorted(used - defined):
            fh.write(f"module {c}; endmodule\n")
    print("stub cells:", sorted(used - defined))
    t0 = time.time()
    # Icarus: Verilator ran out of memory / took > 1 h compiling 200k cell instances; iverilog compiles in ~2 min.
    subprocess.run(["iverilog", "-g2012", "-o", os.path.join(work, "sim.vvp"), "-s", "tb_gate",
                    f"-Ptb_gate.FILL={a.fill}", f"-Ptb_gate.WIN={a.win}", f"-Ptb_gate.HALF={a.period_ns / 2}",
                    os.path.join(HERE, "tb_gate.sv"), os.path.join(HERE, "out", "cells_sim.v"), stubs, wrap, os.path.abspath(a.net)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t1 = time.time()
    subprocess.run(["vvp", "-n", "sim.vvp", f"+START={a.start}"], cwd=work, check=True,
                   stdout=subprocess.DEVNULL)
    t2 = time.time()

    n_ok = n_bad = 0
    found_genesis = False
    found_bad = 0
    for line in open(os.path.join(work, "results.txt")):
        nonce, h7, found = line.split()
        nonce, h7 = int(nonce), int(h7, 16)
        if h7 == m.h7_golden(header, nonce):
            n_ok += 1
        else:
            n_bad += 1
        if nonce == jc.GENESIS_NONCE and h7 == 0:
            found_genesis = True
        # Genesis target: the found flag must be set for the genesis nonce and nowhere else in the window.
        if (found == "1") != (nonce == jc.GENESIS_NONCE):
            found_bad += 1
    print(f"GATE_SIM {a.tag}: outputs={n_ok + n_bad} ok={n_ok} bad={n_bad} genesis_nonce_seen={found_genesis} found_flag_errors={found_bad} "
          f"compile={t1 - t0:.0f}s run={t2 - t1:.0f}s vcd={os.path.getsize(os.path.join(work, 'trace.vcd')) / 1e6:.0f}MB")
    return 0 if (n_bad == 0 and n_ok > 0 and found_bad == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
