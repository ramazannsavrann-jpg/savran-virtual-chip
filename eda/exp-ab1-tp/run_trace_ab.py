"""EXP-AB1-TP: traced switching activity for the AsicBoost miner (sha256d_miner_ab, N lanes), ARGE-M2 method.

Lane 0 = Bitcoin genesis header (version 1); lanes 1..N-1 = the same header with other version values (BIP 310 rolling).
Gate-level Icarus simulation of the synthesized netlist (cell models eda/trace-power/out/cells_sim.v), nonce scan from
genesis nonce - 200, fill 200, VCD window 150 cycles (same defaults as eda/trace-power/run_trace_power.py).
Every valid output, every lane: H7 vs golden; `found` must be set only for lane 0 at the genesis nonce.
Zero-delay simulation: glitches NOT included.
Usage (repo root): python3 eda/exp-ab1-tp/run_trace_ab.py --net <netlist.v> --n 4 --tag ab_n4
"""
import argparse
import os
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TP = os.path.join(ROOT, "eda", "trace-power")
sys.path.insert(0, os.path.join(ROOT, "sha256-virtual-asic", "tests"))
import run_miner_tests as m  # noqa: E402
import run_miner_jc_tests as jc  # noqa: E402

VERSIONS = [0x00000001, 0x20000000, 0x20002000, 0x3FFFE000, 0x2000E000, 0x20400000, 0x21000000, 0x20000004]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--net", required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--fill", type=int, default=200)
    ap.add_argument("--win", type=int, default=150)
    ap.add_argument("--start", type=int, default=jc.GENESIS_NONCE - 200)
    ap.add_argument("--work", default="/tmp/ab1tp")
    ap.add_argument("--period-ns", type=float, default=5.0, help="clock period; must equal the SDC clock for power")
    ap.add_argument("--top", default="sha256d_miner", help="module name in the netlist (PNR netlist: sha256d_miner_ab)")
    a = ap.parse_args()

    work = os.path.join(a.work, f"sim_{a.tag}")
    os.makedirs(work, exist_ok=True)
    g = jc.genesis_header()
    headers = [struct.pack("<I", VERSIONS[k]) + g[4:] for k in range(a.n)]
    assert headers[0] == g
    with open(os.path.join(work, "job.hex"), "w") as fh:
        for h in headers:
            mid, st3, _w2, _w16, _w17 = m.job_words(h)
            fh.write(struct.pack(">8I", *mid).hex() + "\n" + struct.pack(">8I", *st3).hex() + "\n")
        _m, _s, w2, w16, w17 = m.job_words(headers[0])
        for h in headers[1:]:  # the shared hash-1 W chain needs identical block-2 words in every lane
            assert m.job_words(h)[2:] == (w2, w16, w17)
        fh.write(struct.pack(">3I", w2, w16, w17).hex().rjust(64, "0") + "\n")

    wrap = os.path.join(work, "wrap.v")
    with open(wrap, "w") as fh:
        subprocess.run([sys.executable, os.path.join(TP, "make_wrapper.py"), a.net, a.top], check=True, stdout=fh)
    t0 = time.time()
    subprocess.run(["iverilog", "-g2012", "-o", os.path.join(work, "sim.vvp"), "-s", "tb_gate",
                    f"-Ptb_gate.N={a.n}", f"-Ptb_gate.FILL={a.fill}", f"-Ptb_gate.WIN={a.win}", f"-Ptb_gate.HALF={a.period_ns / 2}",
                    os.path.join(HERE, "tb_gate_ab.sv"), os.path.join(TP, "out", "cells_sim.v"), wrap,
                    os.path.abspath(a.net)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t1 = time.time()
    subprocess.run(["vvp", "-n", "sim.vvp", f"+START={a.start}"], cwd=work, check=True, stdout=subprocess.DEVNULL)
    t2 = time.time()

    rows = n_ok = n_bad = flag_err = 0
    genesis_seen = False
    prev = None
    gaps = 0
    for line in open(os.path.join(work, "results.txt")):
        f = line.split()
        nonce = int(f[0])
        if prev is not None and ((nonce - prev) & 0xFFFFFFFF) != 1:
            gaps += 1
        prev = nonce
        rows += 1
        for k in range(a.n):
            h7, found = int(f[1 + 2 * k], 16), f[2 + 2 * k] == "1"
            if h7 == m.h7_golden(headers[k], nonce):
                n_ok += 1
            else:
                n_bad += 1
            want = (k == 0 and nonce == jc.GENESIS_NONCE)
            if want and h7 == 0:
                genesis_seen = True
            if found != want:
                flag_err += 1
    print(f"GATE_SIM {a.tag}: nonces={rows} lane_outputs={n_ok + n_bad} ok={n_ok} bad={n_bad} gaps={gaps} "
          f"genesis_lane0_seen={genesis_seen} found_flag_errors={flag_err} compile={t1 - t0:.0f}s run={t2 - t1:.0f}s "
          f"vcd={os.path.getsize(os.path.join(work, 'trace.vcd')) / 1e6:.0f}MB")
    return 0 if (n_bad == 0 and n_ok > 0 and flag_err == 0 and gaps == 0 and genesis_seen) else 1


if __name__ == "__main__":
    sys.exit(main())
