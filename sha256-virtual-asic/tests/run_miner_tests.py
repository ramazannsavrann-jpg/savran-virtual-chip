"""Verify SAVRAN Miner Core v1 against the golden model.

1) Random jobs: every valid output (nonce, H7) must equal the golden H7 for that nonce.
2) Genesis block: starting just before the real nonce, the core must raise `found` exactly at nonce 2083236893.
Label: SIM.
"""

from __future__ import annotations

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

RTL = os.path.join(ROOT, "rtl", "sha256d_miner.sv")
TB = os.path.join(HERE, "tb_sha256d_miner.sv")


def job_words(header: bytes):
    """Host precompute: midstate, state after rounds 0..2 of block 2, W2, W16, W17."""
    mid = g.midstate(header)
    block2 = header[64:76] + b"\x00\x00\x00\x00" + g.pad(b"\x00" * 80)[80:]
    trace: list = []
    g.compress(list(mid), block2, trace)
    w = g.message_schedule(block2)  # W16, W17 do not depend on W3 (the nonce)
    return mid, list(trace[2]), w[2], w[16], w[17]


def h7_golden(header: bytes, nonce: int) -> int:
    mid = g.midstate(header)
    return g.second_hash_h7_after_round60(mid, header[64:76], nonce)


def simulate(header: bytes, start: int, cycles: int, workdir: str, binary: str):
    mid, st3, w2, w16, w17 = job_words(header)
    with open(os.path.join(workdir, "job.hex"), "w") as fh:
        fh.write(struct.pack(">8I", *mid).hex() + struct.pack(">8I", *st3).hex()
                 + struct.pack(">3I", w2, w16, w17).hex() + "\n")
    subprocess.run([binary, f"+START={start}"], cwd=workdir, check=True, capture_output=True)
    rows = []
    for line in open(os.path.join(workdir, "results.txt")):
        n, h7, f = line.split()
        rows.append((int(n), int(h7, 16), int(f)))
    return rows


RPS_ARGS: list = []  # set from --rps (and --da)
DESIGN = {"rtl": RTL, "mod": None}  # --design da: same tests on rtl/sha256d_miner_da.sv (EXP-DA1)


def tb_file(work: str, path: str) -> str:
    """Return the testbench path; for --design da, a copy that instantiates sha256d_miner_da."""
    if DESIGN["mod"] is None:
        return path
    out = os.path.join(work, "da_" + os.path.basename(path))
    src = open(path).read().replace("sha256d_miner #(.RPS(RPS))", f"{DESIGN['mod']} #(.RPS(RPS), .DA(DA))")
    src = src.replace("parameter int RPS = 1;", "parameter int RPS = 1;\n    parameter int DA = 1;")
    open(out, "w").write(src)
    return out


def proto_test(work: str) -> bool:
    """Audit F1: job change while run = 0 and run toggle restart at nonce_start, all outputs vs golden."""
    tb = tb_file(work, os.path.join(HERE, "tb_sha256d_miner_proto.sv"))
    subprocess.run(["verilator", "--binary", "-Wno-fatal", "--top-module", "tb_sha256d_miner_proto",
                    *RPS_ARGS, "-o", "simp", DESIGN["rtl"], tb], cwd=work, check=True, capture_output=True)
    rng = random.Random(9)
    headers = [bytes(rng.getrandbits(8) for _ in range(80)) for _ in range(2)]
    starts = [1000, 50000]
    with open(os.path.join(work, "jobs.hex"), "w") as fh:
        for h, st in zip(headers, starts):
            mid, st3, w2, w16, w17 = job_words(h)
            fh.write(struct.pack(">8I", *mid).hex() + struct.pack(">8I", *st3).hex()
                     + struct.pack(">4I", w2, w16, w17, st).hex() + "\n")
    subprocess.run([os.path.join(work, "obj_dir", "simp")], cwd=work, check=True, capture_output=True)
    rows = [tuple(int(x, 16) if i == 2 else int(x) for i, x in enumerate(l.split()))
            for l in open(os.path.join(work, "results.txt"))]
    ok = True
    for ph in (0, 1):
        # Attribute each output to its job by nonce range: the pipeline tail of job A may still leave
        # (correctly, still valid) for a cycle after run drops.
        r = [x for x in rows if starts[ph] <= x[1] < starts[ph] + 400]
        ok &= len(r) > 100 and r[0][1] == starts[ph]
        ok &= all(((b[1] - a[1]) & 0xFFFFFFFF) == 1 for a, b in zip(r, r[1:]))
        ok &= all(h == h7_golden(headers[ph], n) for _p, n, h, _f in r)
    return ok


def main() -> int:
    if "--rps" in sys.argv:
        RPS_ARGS.append(f"-GRPS={int(sys.argv[sys.argv.index('--rps') + 1])}")
    if "--design" in sys.argv:
        assert sys.argv[sys.argv.index("--design") + 1] == "da", "--design supports only: da"
    else:
        assert "--da" not in sys.argv, "--da needs --design da"
    if "--design" in sys.argv:
        DESIGN["rtl"] = os.path.join(ROOT, "rtl", "sha256d_miner_da.sv")
        DESIGN["mod"] = "sha256d_miner_da"
        da = int(sys.argv[sys.argv.index("--da") + 1]) if "--da" in sys.argv else 1
        RPS_ARGS.append(f"-GDA={da}")
        print(f"design: sha256d_miner_da DA={da}")
    work = tempfile.mkdtemp(prefix="miner_")
    try:
        subprocess.run(["verilator", "--binary", "-Wno-fatal", "--top-module", "tb_sha256d_miner",
                        "-GCYCLES=400", *RPS_ARGS, "-o", "sim", DESIGN["rtl"], tb_file(work, TB)], cwd=work, check=True, capture_output=True)
        binary = os.path.join(work, "obj_dir", "sim")
        rng = random.Random(5)
        bad = checked = 0
        for _ in range(5):
            header = bytes(rng.getrandbits(8) for _ in range(80))
            start = rng.getrandbits(32) & 0xFFFFF000
            rows = simulate(header, start, 400, work, binary)
            for n, h7, _f in rows:
                checked += 1
                if h7 != h7_golden(header, n):
                    bad += 1
        genesis = g.build_header(1, "00" * 32,
                                 "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b",
                                 1231006505, 0x1D00FFFF, 0)
        gn = 2083236893
        rows = simulate(genesis, gn - 150, 400, work, binary)
        found = [n for n, _h, f in rows if f]
        # Audit B1: the winning nonce equal to nonce_start must not be dropped.
        rows0 = simulate(genesis, gn, 400, work, binary)
        first_ok = rows0[0][0] == gn and [n for n, _h, f in rows0 if f] == [gn]
        # II = 1 and wrap: consecutive nonces every cycle, across 0xFFFFFFFF -> 0.
        hdr = bytes(range(80))
        rows_w = simulate(hdr, 0xFFFFFF80, 400, work, binary)
        consec = all(((b[0] - a[0]) & 0xFFFFFFFF) == 1 for a, b in zip(rows_w, rows_w[1:]))
        wrap_ok = consec and rows_w[0][0] == 0xFFFFFF80 and any(n == 0 for n, _h, _f in rows_w) \
            and all(h == h7_golden(hdr, n) for n, h, _f in rows_w)
        print(f"random jobs: {checked} outputs checked, {bad} mismatches [SIM]")
        print(f"genesis: outputs {rows[0][0]}..{rows[-1][0]}, found nonces {found} (expected [{gn}]) [SIM]")
        proto_ok = proto_test(work)
        print(f"start nonce = winning nonce found: {first_ok}; II=1 + wrap 0xFFFFFFFF->0: {wrap_ok} [SIM]")
        print(f"job change while run=0 + run restart at nonce_start: {proto_ok} [SIM]")
        return 0 if bad == 0 and checked > 0 and found == [gn] and first_ok and wrap_ok and proto_ok else 1
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
