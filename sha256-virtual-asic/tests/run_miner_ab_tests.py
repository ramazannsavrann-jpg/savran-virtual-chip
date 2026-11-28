"""Verify the AsicBoost Miner Core (rtl/sha256d_miner_ab.sv) against the golden model. Label: SIM.

Lanes = header versions (BIP 310 version rolling): same bytes 4..79 apart from the version field, so the same
block-2 words and one shared hash-1 W chain, but N midstates.
1) Random jobs: every valid output, every lane: H7 equals golden for that lane's header and nonce.
2) Genesis: lane 1 holds the real genesis header (version 1), other lanes other versions; `found` must rise only
   on lane 1 at nonce 2083236893, also when nonce_start is the winning nonce.
3) II = 1: consecutive nonces every clock, including the 0xFFFFFFFF -> 0 wrap.
Usage: python3 sha256-virtual-asic/tests/run_miner_ab_tests.py [--n 4] [--rps 1]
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

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "golden"))
sys.path.insert(0, HERE)
import sha256_golden as g  # noqa: E402
from run_miner_tests import h7_golden, job_words  # noqa: E402

RTL = [os.path.join(ROOT, "rtl", "sha256d_miner.sv"), os.path.join(ROOT, "rtl", "sha256d_miner_ab.sv")]
CYCLES = 400


def tb_source(n: int) -> str:
    return f"""`timescale 1ns/1ps
module tb #(parameter integer RPS = 1);
  reg clk = 0; always #5 clk = ~clk;
  reg rst_n = 0, run = 0; reg [31:0] nonce_start; reg [{n}*256-1:0] mid, st3; reg [31:0] w2, w16, w17;
  wire [{n}-1:0] found; wire [{n}*32-1:0] h7_out; wire [31:0] nonce_out; wire out_valid;
  reg [255:0] mem [0:{2 * n}]; integer c, k, fd;
  sha256d_miner_ab #(.N({n}), .RPS(RPS)) dut(.clk(clk), .rst_n(rst_n), .run(run), .nonce_start(nonce_start), .mid(mid),
    .st3(st3), .w2(w2), .w16(w16), .w17(w17), .found(found), .h7_out(h7_out), .nonce_out(nonce_out), .out_valid(out_valid));
  initial begin
    $readmemh("job.hex", mem);
    for (k = 0; k < {n}; k = k + 1) begin mid[256*k +: 256] = mem[2*k]; st3[256*k +: 256] = mem[2*k+1]; end
    {{w2, w16, w17}} = mem[{2 * n}][95:0];
    if (!$value$plusargs("START=%d", nonce_start)) nonce_start = 0;
    fd = $fopen("results.txt", "w");
    @(posedge clk); @(posedge clk); rst_n = 1; run = 1;
    for (c = 0; c < {CYCLES}; c = c + 1) begin
      @(posedge clk); #1;
      if (out_valid) begin
        $fwrite(fd, "%0d", nonce_out);
        for (k = 0; k < {n}; k = k + 1) $fwrite(fd, " %08h %0d", h7_out[32*k +: 32], found[k]);
        $fwrite(fd, "\\n");
      end
    end
    $fclose(fd); $finish;
  end
endmodule
"""


def versions_of(header: bytes, n: int, rng: random.Random) -> list[bytes]:
    """N headers that differ only in the version field (bytes 0..3)."""
    out, seen = [], set()
    while len(out) < n:
        v = rng.getrandbits(32)
        if v in seen:
            continue
        seen.add(v)
        out.append(struct.pack("<I", v) + header[4:])
    return out


def simulate(headers: list[bytes], start: int, work: str, binary: str):
    lines = []
    for h in headers:
        mid, st3, *_ = job_words(h)
        lines.append(struct.pack(">8I", *mid).hex())
        lines.append(struct.pack(">8I", *st3).hex())
    _m, _s, w2, w16, w17 = job_words(headers[0])
    for h in headers[1:]:
        assert job_words(h)[2:] == (w2, w16, w17), "lanes must share block-2 words"
    lines.append(("00" * 20) + struct.pack(">3I", w2, w16, w17).hex())
    open(os.path.join(work, "job.hex"), "w").write("\n".join(lines) + "\n")
    subprocess.run([binary, f"+START={start}"], cwd=work, check=True, capture_output=True)
    rows = []
    for ln in open(os.path.join(work, "results.txt")):
        f = ln.split()
        rows.append((int(f[0]), [(int(f[1 + 2 * k], 16), int(f[2 + 2 * k])) for k in range(len(headers))]))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=4)
    ap.add_argument("--rps", type=int, default=1)
    args = ap.parse_args()
    work = tempfile.mkdtemp(prefix="miner_ab_")
    try:
        open(os.path.join(work, "tb.sv"), "w").write(tb_source(args.n))
        subprocess.run(["verilator", "--binary", "-Wno-fatal", "--top-module", "tb", f"-GRPS={args.rps}",
                        "-o", "sim", *RTL, "tb.sv"], cwd=work, check=True, capture_output=True)
        binary = os.path.join(work, "obj_dir", "sim")
        rng = random.Random(21 + args.n)
        bad = checked = 0
        for _ in range(3):
            headers = versions_of(bytes(rng.getrandbits(8) for _ in range(80)), args.n, rng)
            start = rng.getrandbits(32) & 0xFFFFF000
            for nonce, lanes in simulate(headers, start, work, binary):
                for h, (h7, _f) in zip(headers, lanes):
                    checked += 1
                    bad += h7 != h7_golden(h, nonce)
        gen = g.build_header(1, "00" * 32, "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b",
                             1231006505, 0x1D00FFFF, 0)
        gn = 2083236893
        others = versions_of(gen, args.n, random.Random(3))
        headers = [others[0], gen] + others[2:] if args.n > 1 else [gen]
        lane = 1 if args.n > 1 else 0
        ok_gen = True
        for start in (gn - 150, gn):
            rows = simulate(headers, start, work, binary)
            hits = [(n, k) for n, lanes in rows for k, (_h, f) in enumerate(lanes) if f]
            ok_gen &= hits == [(gn, lane)] and rows[0][0] == start
            ok_gen &= all(h == h7_golden(hd, n) for n, lanes in rows for hd, (h, _f) in zip(headers, lanes))
        hdrs = versions_of(bytes(range(80)), args.n, random.Random(4))
        rows = simulate(hdrs, 0xFFFFFF80, work, binary)
        ok_wrap = rows[0][0] == 0xFFFFFF80 and any(n == 0 for n, _l in rows) and \
            all(((b[0] - a[0]) & 0xFFFFFFFF) == 1 for a, b in zip(rows, rows[1:]))
        print(f"N={args.n} RPS={args.rps}: random jobs {checked} lane-outputs, {bad} mismatches [SIM]")
        print(f"genesis only on lane {lane} at {gn} (also start = winning nonce): {ok_gen}; II=1 + wrap: {ok_wrap} [SIM]")
        return 0 if checked and not bad and ok_gen and ok_wrap else 1
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
