"""EXP-AB1: check ablation/ha_wchain.sv against the golden message schedule.

For random header tails (W0..W2) and nonces, hold the nonce, let the pipeline settle, and compare every
output word W(4..63) with golden.message_schedule() of block 2. Uses Icarus Verilog.
Usage: python3 sha256-virtual-asic/tests/run_wchain_tests.py [--rps N] [--cases 20]
"""

from __future__ import annotations

import argparse
import os
import random
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "golden"))
import sha256_golden as g  # noqa: E402

RTL = os.path.join(ROOT, "rtl", "ablation", "ha_wchain.sv")


def golden_words(tail12: bytes, nonce: int) -> tuple[list[int], int, int, int]:
    block = tail12 + struct.pack("<I", nonce)
    block = block + b"\x80" + b"\x00" * 39 + struct.pack(">Q", 640)
    assert len(block) == 64
    w = g.message_schedule(block)
    return w, w[2], w[16], w[17]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rps", type=int, default=1)
    ap.add_argument("--cases", type=int, default=20)
    ap.add_argument("--stream", type=int, default=150, help="cycles of a new nonce every clock (0 = off)")
    args = ap.parse_args()
    rc = held(args)
    if args.stream:
        rc |= stream(args)
    return rc


def stream(args) -> int:
    """New nonce every clock (same job). After posedge q, stage s must show the words of the nonce applied at q - s."""
    ns = (61 + args.rps - 1) // args.rps
    rng = random.Random(777 + args.rps)
    tail = bytes(rng.getrandbits(8) for _ in range(12))
    nonces = [rng.getrandbits(32) for _ in range(args.stream)]
    _, w2, w16, w17 = golden_words(tail, 0)
    sched = [golden_words(tail, n)[0] for n in nonces]
    tb = f"""`timescale 1ns/1ps
module tb;
  reg clk = 0; always #5 clk = ~clk;
  reg [31:0] nonce; reg [31:0] mem [0:{args.stream - 1}]; wire [60*32-1:0] words; integer k, q;
  ha_wchain #(.RPS({args.rps})) dut(.clk(clk), .nonce(nonce), .w2(32'h{w2:08x}), .w16(32'h{w16:08x}), .w17(32'h{w17:08x}), .words(words));
  initial begin
    $readmemh("n.hex", mem);
    nonce = mem[0];
    for (q = 0; q < {args.stream}; q = q + 1) begin
      @(posedge clk); #1;
      for (k = 0; k < 60; k = k + 1) $display("%0d %0d %08h", q, k, words[32*k +: 32]);
      if (q + 1 < {args.stream}) nonce = mem[q + 1];
    end
    $finish;
  end
endmodule
"""
    with tempfile.TemporaryDirectory() as work:
        open(os.path.join(work, "n.hex"), "w").write("\n".join(f"{n:08x}" for n in nonces) + "\n")
        open(os.path.join(work, "tb.v"), "w").write(tb)
        exe = os.path.join(work, "sim")
        subprocess.run(["iverilog", "-g2012", "-o", exe, RTL, os.path.join(work, "tb.v")], check=True)
        out = subprocess.run(["vvp", exe], cwd=work, capture_output=True, text=True, check=True).stdout.split("\n")
    bad = checked = 0
    for ln in out:
        f = ln.split()
        if len(f) != 3 or not f[0].isdigit():
            continue
        q, k = int(f[0]), int(f[1])
        src = q - k // args.rps
        if src < 0:
            continue
        if "x" in f[2] or "z" in f[2]:
            got = -1
        else:
            got = int(f[2], 16)
        checked += 1
        if got != sched[src][k + 4]:
            bad += 1
            if bad <= 5:
                print(f"stream q={q} W{k + 4}: got {got:08x} want {sched[src][k + 4]:08x}")
    print(f"RPS={args.rps} stream: {checked - bad}/{checked} words match (stages={ns})")
    return 1 if bad or checked == 0 else 0


def held(args) -> int:
    ns = (61 + args.rps - 1) // args.rps
    rng = random.Random(12345 + args.rps)
    cases = []
    for _ in range(args.cases):
        tail = bytes(rng.getrandbits(8) for _ in range(12))
        nonce = rng.getrandbits(32)
        w, w2, w16, w17 = golden_words(tail, nonce)
        cases.append((nonce, w2, w16, w17, w))
    lines = []
    for nonce, w2, w16, w17, _ in cases:
        lines.append(f"  nonce=32'h{nonce:08x}; w2=32'h{w2:08x}; w16=32'h{w16:08x}; w17=32'h{w17:08x};")
        lines.append(f"  repeat ({ns + 3}) @(posedge clk); #1;")
        lines.append("  for (k = 0; k < 60; k = k + 1) $display(\"%0d %08h\", k, words[32*k +: 32]);")
    tb = f"""`timescale 1ns/1ps
module tb;
  reg clk = 0; always #5 clk = ~clk;
  reg [31:0] nonce, w2, w16, w17; wire [60*32-1:0] words; integer k;
  ha_wchain #(.RPS({args.rps})) dut(.clk(clk), .nonce(nonce), .w2(w2), .w16(w16), .w17(w17), .words(words));
  initial begin
{chr(10).join(lines)}
  $finish;
  end
endmodule
"""
    with tempfile.TemporaryDirectory() as work:
        tbf = os.path.join(work, "tb.v")
        open(tbf, "w").write(tb)
        exe = os.path.join(work, "sim")
        subprocess.run(["iverilog", "-g2012", "-o", exe, RTL, tbf], check=True)
        out = subprocess.run(["vvp", exe], capture_output=True, text=True, check=True).stdout.split("\n")
    vals = [ln.split() for ln in out if ln and ln[0].isdigit()]
    bad = 0
    for c, (_, _, _, _, w) in enumerate(cases):
        for k in range(60):
            got = int(vals[c * 60 + k][1], 16)
            if got != w[k + 4]:
                bad += 1
                if bad <= 5:
                    print(f"case {c} word W{k + 4}: got {got:08x} want {w[k + 4]:08x}")
    total = len(cases) * 60
    print(f"RPS={args.rps}: {total - bad}/{total} words match")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
