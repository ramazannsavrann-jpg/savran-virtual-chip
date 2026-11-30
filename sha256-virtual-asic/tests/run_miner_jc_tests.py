"""EXP-JC1: verify sha256d_miner_jc against the golden model and against sha256d_miner. Label: SIM.

sha256d_miner_jc must have the same parameter RPS, ports, cycle behaviour and latency as sha256d_miner. Its
hash-1 per-job constant fields come straight from the job ports, which is only correct under the JOB PROTOCOL
(mid/st3/w2/w16/w17/nonce_start change only while run = 0). These tests check that contract, written without
reference to the jc implementation:

  random      5 random jobs, every valid output's H7 vs golden
  genesis     real Bitcoin genesis header: found exactly at nonce 2083236893
  winner      nonce_start == winning nonce: first output is that nonce and it is found
  wrap        II = 1 and nonce wrap 0xFFFFFFFF -> 0
  proto       job change while run = 0 (one clock after run drops), run restart at nonce_start
  b2b         targeted: job ports change IN THE SAME CYCLE run drops, run rises again 1..5 clocks later,
              8 jobs with different st3/w16/w17 (some share the midstate), disjoint nonce ranges, short runs
              (no output / exactly one output), a genesis job (found) and a wrap job
  randproto   protocol-compliant random run toggling with random gaps, junk on the ports while run = 0,
              rst_n pulses while run = 0, job repeats and midstate-sharing jobs

Every test checks, per output in time order: the exact expected nonce sequence (start of every run phase,
consecutive nonces, exact output count = run_cycles + 2 - LAT), H7 == golden for the job the nonce belongs
to, found == (golden H7 == 0) with found_nonce == nonce. Every test also runs sha256d_miner in the same
testbench with identical stimulus and requires identical out_valid and found on every cycle, and identical
h7_out/nonce_out/found_nonce on every cycle where the reference out_valid = 1.

EXP-JC1b: sha256d_miner_jc has a parameter HKFIX (1 = EXP-JC1, default; 0 = EXP-JC1b variant). --hkfix selects
the variant(s); every check above is applied unchanged to every (HKFIX, RPS) combination.

Usage: run_miner_jc_tests.py [--rps 1,2,3,4] [--hkfix 1 | 0,1] [--jc-rtl PATH] [--keep]
"""

from __future__ import annotations

import argparse
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "golden"))
import sha256_golden as g  # noqa: E402

RTL_REF = os.path.join(ROOT, "rtl", "sha256d_miner.sv")
RTL_JC = os.path.join(ROOT, "rtl", "sha256d_miner_jc.sv")
TB = os.path.join(HERE, "tb_sha256d_miner_jc.sv")
GENESIS_NONCE = 2083236893
M32 = 0xFFFFFFFF


def genesis_header() -> bytes:
    return g.build_header(1, "00" * 32, "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b",
                          1231006505, 0x1D00FFFF, 0)


def lat(rps: int) -> int:
    ns = (61 + rps - 1) // rps
    return 2 * ns + 3


def job_words(header: bytes):
    """Host precompute: midstate, state after rounds 0..2 of block 2, W2, W16, W17."""
    mid = g.midstate(header)
    block2 = header[64:76] + b"\x00\x00\x00\x00" + g.pad(b"\x00" * 80)[80:]
    trace: list = []
    g.compress(list(mid), block2, trace)
    w = g.message_schedule(block2)  # W16, W17 do not depend on W3 (the nonce)
    return mid, list(trace[2]), w[2], w[16], w[17]


_MID: dict = {}
_H7: dict = {}


def h7_golden(header: bytes, nonce: int) -> int:
    key = (header, nonce)
    if key not in _H7:
        if header not in _MID:
            _MID[header] = g.midstate(header)
        _H7[key] = g.second_hash_h7_after_round60(_MID[header], header[64:76], nonce)
    return _H7[key]


class Seg:
    """One run phase: job `header` from nonce `start` for `run` clocks, then `gap` clocks with run = 0."""

    def __init__(self, header: bytes, start: int, run: int, gap: int, flags: int = 0):
        assert gap >= 1 and run >= 1
        assert not (flags & 1) or gap >= 3, "junk needs gap >= 3"
        assert not (flags & 2) or gap >= 3, "reset pulse needs gap >= 3"
        assert not (flags & 4) or gap >= 2, "late job change needs gap >= 2"
        self.header, self.start, self.run, self.gap, self.flags = header, start & M32, run, gap, flags

    def line(self) -> str:
        mid, st3, w2, w16, w17 = job_words(self.header)
        return (struct.pack(">8I", *mid) + struct.pack(">8I", *st3)
                + struct.pack(">7I", w2, w16, w17, self.start, self.run, self.gap, self.flags)).hex()

    def expected(self, latency: int) -> list:
        n = self.run + 2 - latency if self.run >= latency - 1 else 0
        return [(self.start + j) & M32 for j in range(n)]


def simulate(binary: str, work: str, segs: list):
    with open(os.path.join(work, "sched.hex"), "w") as fh:
        for s in segs:
            fh.write(s.line() + "\n")
    subprocess.run([binary, f"+NSEG={len(segs)}"], cwd=work, check=True, capture_output=True)
    rows = []
    for ln in open(os.path.join(work, "results.txt")):
        c, n, h, f, fn = ln.split()
        rows.append((int(c), int(n), int(h, 16), int(f), int(fn)))
    diff = [ln.rstrip() for ln in open(os.path.join(work, "diff.txt"))]
    compared, r_cnt, d_cnt, bad = (int(x) for x in open(os.path.join(work, "summary.txt")).read().split())
    return rows, diff, (compared, r_cnt, d_cnt, bad)


def check(name: str, rps: int, segs: list, rows: list, diff: list, summ: tuple, extra=None):
    """Return (ok, outputs_checked, list of failure messages)."""
    L = lat(rps)
    fails = []
    exp = [(i, n) for i, s in enumerate(segs) for n in s.expected(L)]
    if len(rows) != len(exp):
        fails.append(f"output count {len(rows)} != expected {len(exp)}")
    for k, ((cyc, n, h7, f, fn), (si, en)) in enumerate(zip(rows, exp)):
        s = segs[si]
        if n != en:
            fails.append(f"output #{k} cycle {cyc}: nonce_out {n:#010x} != expected {en:#010x} "
                         f"(segment {si}, start {s.start:#010x})")
            break
        gh = h7_golden(s.header, n)
        if h7 != gh:
            fails.append(f"output #{k} cycle {cyc}: H7 {h7:08x} != golden {gh:08x}; minimal input: RPS={rps} "
                         f"header={s.header.hex()} nonce={n} (segment {si})")
            break
        if f != int(gh == 0) or (f and fn != n):
            fails.append(f"output #{k} cycle {cyc}: found={f} found_nonce={fn:#010x}, golden H7={gh:08x} "
                         f"nonce={n:#010x} (segment {si})")
            break
    # II = 1: within one run phase outputs are on consecutive cycles.
    k = 0
    for si, s in enumerate(segs):
        m = len(s.expected(L))
        cyc = [r[0] for r in rows[k:k + m]]
        if any(b - a != 1 for a, b in zip(cyc, cyc[1:])):
            fails.append(f"segment {si}: outputs not on consecutive cycles (II != 1): cycles {cyc[:8]}...")
        k += m
    compared, r_cnt, d_cnt, bad = summ
    if bad or diff:
        fails.append(f"differential vs sha256d_miner: {bad} mismatching cycles of {compared}; first: {diff[0]}")
    if r_cnt != d_cnt:
        fails.append(f"differential: reference valid cycles {r_cnt} != dut {d_cnt}")
    if extra is not None:
        msg = extra(rows)
        if msg:
            fails.append(msg)
    return not fails, len(rows), compared, fails


def found_list(rows):
    return [n for _c, n, _h, f, _fn in rows if f]


def build_tests(rps: int):
    L = lat(rps)
    gen = genesis_header()
    gn = GENESIS_NONCE
    tests = []

    rng = random.Random(5)
    segs = []
    for i in range(5):
        hdr = bytes(rng.getrandbits(8) for _ in range(80))
        segs.append(Seg(hdr, (rng.getrandbits(32) & 0xFFFFF000), 400, 3))
    tests.append(("random", segs, None))

    tests.append(("genesis", [Seg(gen, gn - 150, 400, 2)],
                  lambda r: None if found_list(r) == [gn] else f"genesis found {found_list(r)} != [{gn}]"))

    tests.append(("winner", [Seg(gen, gn, L + 20, 2)],
                  lambda r: None if r and r[0][1] == gn and found_list(r) == [gn]
                  else f"start=winner: first {r[0][1] if r else None}, found {found_list(r)}"))

    hdr = bytes(range(80))
    tests.append(("wrap", [Seg(hdr, 0xFFFFFF80, 400, 2)],
                  lambda r: None if any(x[1] == 0 for x in r) and r[0][1] == 0xFFFFFF80 else "wrap not crossed"))

    rng = random.Random(9)
    h = [bytes(rng.getrandbits(8) for _ in range(80)) for _ in range(2)]
    tests.append(("proto", [Seg(h[0], 1000, 300, 2, flags=4), Seg(h[1], 50000, 300, 2)], None))

    # Targeted b2b: ports switch in the same cycle run drops (flags = 0), gaps 1..5, disjoint nonce ranges.
    rng = random.Random(77)
    rh = lambda: bytes(rng.getrandbits(8) for _ in range(80))  # noqa: E731
    a, c, d = rh(), rh(), rh()
    b = a[:64] + rh()[64:]   # same midstate as a, different st3/w2/w16/w17
    e = d[:64] + rh()[64:]   # same midstate as d
    f = rh()
    b2b = [
        Seg(a, 0x10000000, L + 40, 1),
        Seg(b, 0x20000000, L + 40, 2),
        Seg(c, 0x30000000, L // 2, 3),        # short run: pipeline partly filled, no outputs
        Seg(gen, gn - 30, L + 60, 5),         # contains the winning nonce
        Seg(d, 0x50000000, L + 40, 1),
        Seg(a, 0x60000000, L + 40, 1),        # back to job a
        Seg(e, 0x70000000, L - 1, 1),         # boundary: exactly one output
        Seg(f, 0x80000000, L - 2, 1),         # boundary: no output
        Seg(c, 0xFFFFFFF0, L + 40, 4),        # wraps
        Seg(d, 0x90000000, L + 40, 1),
    ]
    for x, y in zip(b2b, b2b[1:]):
        jx, jy = job_words(x.header), job_words(y.header)
        assert jx[1] != jy[1] and jx[3] != jy[3] and jx[4] != jy[4], "consecutive jobs must differ in st3/w16/w17"
    tests.append(("b2b", b2b,
                  lambda r: None if found_list(r) == [gn] else f"b2b found {found_list(r)} != [{gn}]"))

    # Random protocol-compliant stimulus.
    rng = random.Random(1000 + rps)
    segs = []
    hdr = rh()
    start = 0
    for k in range(24):
        kind = rng.random()
        if k == 0 or kind < 0.45:
            hdr = bytes(rng.getrandbits(8) for _ in range(80))
            start = (k << 27) | rng.getrandbits(20)
        elif kind < 0.75:
            hdr = hdr[:64] + bytes(rng.getrandbits(8) for _ in range(16))   # same midstate, new tail
            start = (k << 27) | rng.getrandbits(20)
        # else: restart the same job at the same nonce_start
        run = rng.choice([1, 2, L - 2, L - 1, L, L + 1, rng.randint(1, 2 * L + 50), rng.randint(L, 2 * L + 50)])
        gap = rng.randint(1, 8)
        flags = 0
        if gap >= 3:
            flags = rng.choice([0, 1, 2, 3, 4, 5, 7])
        elif gap == 2:
            flags = rng.choice([0, 4])
        segs.append(Seg(hdr, start, run, gap, flags))
    tests.append(("randproto", segs, None))
    return tests


def build(rps: int, jc_rtl: str, work: str, hkfix: int = 1) -> str:
    cmd = ["verilator", "--binary", "-Wno-fatal", "--top-module", "tb_sha256d_miner_jc", f"-GRPS={rps}",
           f"-GHKFIX={hkfix}",
           "-MAKEFLAGS", "OPT_FAST=-O1 OPT_SLOW=-O0 OPT_GLOBAL=-O0", "-o", "sim", RTL_REF, jc_rtl, TB]
    p = subprocess.run(cmd, cwd=work, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"verilator build failed for HKFIX={hkfix} RPS={rps}:\n{p.stdout[-3000:]}\n{p.stderr[-3000:]}")
    return os.path.join(work, "obj_dir", "sim")


def run_rps(rps: int, jc_rtl: str, keep: bool, hkfix: int = 1):
    work = tempfile.mkdtemp(prefix=f"miner_jc_hk{hkfix}_rps{rps}_")
    results = []
    try:
        binary = build(rps, jc_rtl, work, hkfix)
        for name, segs, extra in build_tests(rps):
            rows, diff, summ = simulate(binary, work, segs)
            results.append((name, *check(name, rps, segs, rows, diff, summ, extra)))
    except Exception as exc:  # build failure etc.
        results.append(("build/run", False, 0, 0, [str(exc)]))
    finally:
        if keep:
            print(f"HKFIX={hkfix} RPS={rps}: work dir kept at {work}")
        else:
            shutil.rmtree(work, ignore_errors=True)
    return hkfix, rps, results


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rps", default="1,2,3,4")
    ap.add_argument("--hkfix", default="1", help="DUT HKFIX value(s), comma list, e.g. 0,1 (default 1)")
    ap.add_argument("--jc-rtl", default=RTL_JC)
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--jobs", type=int, default=max(1, min(4, os.cpu_count() or 1)))
    args = ap.parse_args(argv)
    if not os.path.exists(args.jc_rtl):
        print(f"missing DUT RTL: {args.jc_rtl}")
        return 2
    rps_list = [int(x) for x in args.rps.split(",")]
    hk_list = [int(x) for x in args.hkfix.split(",")]
    combos = [(h, r) for h in hk_list for r in rps_list]
    with ThreadPoolExecutor(max_workers=args.jobs) as ex:
        out = list(ex.map(lambda hr: run_rps(hr[1], args.jc_rtl, args.keep, hr[0]), combos))
    all_ok = True
    for hkfix, rps, results in out:
        rps_ok = all(r[1] for r in results)
        all_ok &= rps_ok
        print(f"HKFIX={hkfix} RPS={rps} (LAT={lat(rps)}): {'PASS' if rps_ok else 'FAIL'} [SIM]")
        for name, ok, n, compared, fails in results:
            print(f"  {name:10s} {'ok  ' if ok else 'FAIL'} outputs vs golden: {n}, cycles compared vs sha256d_miner: "
                  f"{compared}")
            for msg in fails:
                print(f"      {msg}")
    print("FUNCTIONAL (SIM, vs golden + vs sha256d_miner)" if all_ok else "NOT FUNCTIONAL")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
