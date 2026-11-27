"""Compare the SHA-256 RTL core against the golden model for several UNROLL variants.

Usage: python run_rtl_tests.py [--unroll 1,2,4,8] [--n 200]
Writes a JSON record per variant to runs/rtl_results.json (label: SIM).
"""

from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "golden"))
import sha256_golden as g  # noqa: E402

RTL = os.path.join(ROOT, "rtl", "sha256_core.sv")
TB = os.path.join(HERE, "tb_sha256_core.sv")


def make_vectors(n: int, seed: int = 2026):
    rng = random.Random(seed)
    vecs = []
    # Fixed cases: empty-string block from H0, genesis header block 2 from its midstate.
    vecs.append((list(g.H0), g.pad(b"")))
    genesis = g.build_header(1, "00" * 32,
                             "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b",
                             1231006505, 0x1D00FFFF, 2083236893)
    vecs.append((g.midstate(genesis), genesis[64:80] + g.pad(b"\x00" * 80)[80:]))
    while len(vecs) < n:
        state = [rng.getrandbits(32) for _ in range(8)]
        block = bytes(rng.getrandbits(8) for _ in range(64))
        vecs.append((state, block))
    return vecs


def run_variant(unroll: int, vecs) -> dict:
    work = tempfile.mkdtemp(prefix=f"sha_u{unroll}_")
    try:
        with open(os.path.join(work, "vectors.hex"), "w") as fh:
            for state, block in vecs:
                fh.write(struct.pack(">8I", *state).hex() + block.hex() + "\n")
        cmd = ["verilator", "--binary", "-Wno-fatal", "--top-module", "tb_sha256_core",
               f"-GUNROLL={unroll}", f"-GN={len(vecs)}", "-o", "sim", RTL, TB]
        subprocess.run(cmd, cwd=work, check=True, capture_output=True, text=True)
        subprocess.run([os.path.join(work, "obj_dir", "sim")], cwd=work, check=True,
                       capture_output=True, text=True)
        lines = open(os.path.join(work, "results.txt")).read().split("\n")
        mismatches, cycles = 0, set()
        for (state, block), line in zip(vecs, lines):
            got_hex, cyc = line.split()
            expected = struct.pack(">8I", *g.compress(list(state), block)).hex()
            if got_hex != expected:
                mismatches += 1
            cycles.add(int(cyc))
        return {
            "design": "sha256_core",
            "params": {"UNROLL": unroll},
            "vectors": len(vecs),
            "mismatches": mismatches,
            "cycles_per_compression": sorted(cycles),
            "label": "SIM",
            "correct": mismatches == 0,
        }
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--unroll", default="1,2,4,8")
    ap.add_argument("--n", type=int, default=200)
    args = ap.parse_args()
    vecs = make_vectors(args.n)
    results = [run_variant(int(u), vecs) for u in args.unroll.split(",")]
    os.makedirs(os.path.join(ROOT, "..", "runs"), exist_ok=True)
    with open(os.path.join(ROOT, "..", "runs", "rtl_results.json"), "w") as fh:
        json.dump(results, fh, indent=2)
    for r in results:
        print(f"UNROLL={r['params']['UNROLL']:>2}  vectors={r['vectors']}  "
              f"mismatches={r['mismatches']}  cycles={r['cycles_per_compression']}  [{r['label']}]")
    return 0 if all(r["correct"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
