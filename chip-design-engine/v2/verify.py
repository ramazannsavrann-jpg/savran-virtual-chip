"""Functional verification of a generated NTT unit: Icarus Verilog simulation vs the FIPS 203 golden model.

Vectors: all-zero, all q-1, unit impulses at 0/1/255, ramp, and random polynomials (seeded).
A design is FUNCTIONAL only if every output coefficient of every vector matches and the SIM cycle
count equals the engine's static prediction (so the analytic model can be trusted for ranking).
"""
from __future__ import annotations

import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "workloads", "ntt_mlkem"))
import golden  # noqa: E402
import gen_ntt  # noqa: E402

Q = golden.Q


def vectors(n_random=6, seed=2026):
    r = random.Random(seed)
    vs = [[0] * 256, [Q - 1] * 256, [1] + [0] * 255, [0, 1] + [0] * 254, [0] * 255 + [1],
          [i % Q for i in range(256)]]
    vs += [[r.randrange(Q) for _ in range(256)] for _ in range(n_random)]
    return vs


def simulate(g, n_random=6, seed=2026, keep_dir=None):
    gen = gen_ntt.generate(g)
    vs = vectors(n_random, seed)
    work = keep_dir or tempfile.mkdtemp(prefix="ntt_sim_")
    os.makedirs(work, exist_ok=True)
    with open(os.path.join(work, "dut.v"), "w") as fh:
        fh.write(gen["verilog"])
    with open(os.path.join(work, "tb.v"), "w") as fh:
        fh.write(gen_ntt.TB.replace("NV", str(len(vs))))
    with open(os.path.join(work, "vec.hex"), "w") as fh:
        for v in vs:
            fh.write("\n".join(f"{x:03x}" for x in v) + "\n")
    c = subprocess.run(["iverilog", "-g2005", "-o", "sim", "tb.v", "dut.v"], cwd=work, capture_output=True,
                       text=True, timeout=600)
    if c.returncode:
        return {"ok": False, "reason": "iverilog compile failed: " + c.stderr[-800:], "dir": work}
    r = subprocess.run(["vvp", "-n", "sim"], cwd=work, capture_output=True, text=True, timeout=1800)
    try:
        lines = open(os.path.join(work, "out.txt")).read().split("\n")
    except FileNotFoundError:
        return {"ok": False, "reason": "no simulation output: " + r.stdout[-400:] + r.stderr[-400:], "dir": work}
    cycles, outs, cur = [], [], None
    for ln in lines:
        if ln.startswith("C "):
            cycles.append(int(ln[2:]))
            cur = []
            outs.append(cur)
        elif ln.strip() and cur is not None:
            cur.append(int(ln))
    mism = 0
    for v, o in zip(vs, outs):
        want = golden.ntt(v)
        mism += sum(1 for a, b in zip(want, o) if a != b) + abs(len(o) - 256)
    if len(outs) != len(vs):
        return {"ok": False, "reason": f"simulation produced {len(outs)}/{len(vs)} results", "dir": work}
    if mism:
        return {"ok": False, "reason": f"{mism} coefficient mismatches vs FIPS 203 golden NTT", "dir": work,
                "cycles": cycles}
    if len(set(cycles)) != 1 or cycles[0] != gen["pred_cycles"]:
        return {"ok": False, "reason": f"SIM cycles {cycles} != predicted {gen['pred_cycles']}", "dir": work}
    if not keep_dir:
        subprocess.run(["rm", "-rf", work])
    return {"ok": True, "cycles_sim": cycles[0], "vectors": len(vs), "lat": gen["lat"], "gaps": gen["gaps"]}
