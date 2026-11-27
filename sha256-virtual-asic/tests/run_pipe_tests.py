"""Stream vectors through sha256_pipe (one per clock) and compare every output with the golden model.

Usage: python run_pipe_tests.py [--stages 1,2,4,8,16,32,64] [--n 100]   (label: SIM)
"""

from __future__ import annotations

import argparse
import os
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "golden"))
import run_rtl_tests as rt  # noqa: E402
import sha256_golden as g  # noqa: E402

DESIGNS = {"pipe": ("sha256_pipe.sv", "tb_sha256_pipe", 0), "pipe_pc": ("sha256_pipe_pc.sv", "tb_sha256_pipe_pc", 1),
           "pipe_csa": ("sha256_pipe_csa.sv", "tb_sha256_pipe_csa", 1)}


def run(stages: int, vecs, design: str = "pipe") -> tuple[int, int, int]:
    rtl_name, top, _extra = DESIGNS[design]
    rtl = os.path.join(ROOT, "rtl", rtl_name)
    tb = os.path.join(HERE, top + ".sv")
    work = tempfile.mkdtemp(prefix=f"pipe_s{stages}_")
    try:
        with open(os.path.join(work, "vectors.hex"), "w") as fh:
            fh.write("".join(struct.pack(">8I", *s).hex() + b.hex() + "\n" for s, b in vecs))
        subprocess.run(["verilator", "--binary", "-Wno-fatal", "--top-module", top,
                        f"-GSTAGES={stages}", f"-GN={len(vecs)}", "-o", "sim", rtl, tb],
                       cwd=work, check=True, capture_output=True)
        subprocess.run([os.path.join(work, "obj_dir", "sim")], cwd=work, check=True, capture_output=True)
        lines = [l for l in open(os.path.join(work, "results.txt")).read().split("\n") if l]
        latency = int([l for l in lines if l.startswith("LATENCY")][0].split()[1])
        outs = [l.split()[0] for l in lines if not l.startswith("LATENCY")]
        mism = sum(o != struct.pack(">8I", *g.compress(list(s), b)).hex() for (s, b), o in zip(vecs, outs))
        mism += abs(len(outs) - len(vecs))
        return len(outs), mism, latency
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stages", default="1,2,4,8,16,32,64")
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--design", choices=list(DESIGNS), default="pipe")
    args = ap.parse_args()
    vecs = rt.make_vectors(args.n)
    ok = True
    for s in (int(x) for x in args.stages.split(",")):
        outs, mism, lat = run(s, vecs, args.design)
        print(f"{args.design} STAGES={s:>2} outputs={outs} mismatches={mism} latency={lat} throughput=1/cycle [SIM]")
        ok &= mism == 0 and lat == s + DESIGNS[args.design][2]
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
