"""EQ-1 anchor (audit F1): the FIPS reference in eq1_round.sv must reproduce hashlib SHA-256, simulated in Icarus
(a different front end from the Yosys proof). One-block messages: state = IV, window = W[0..15], hkw = IV.h + K0 + W0;
eq1_round #(R=64, START=0): reference state + IV must equal hashlib's digest, and the RTL comparison must give bad = 0.
Usage (repo root): python3 formal/eq1/anchor.py   -> exit 0 if all messages pass."""
import hashlib
import os
import struct
import subprocess
import sys
import tempfile

D = os.path.dirname(os.path.abspath(__file__))
RTL = os.path.join(D, "..", "..", "sha256-virtual-asic", "rtl", "sha256d_miner.sv")
IV = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]
MSGS = [b"", b"abc", b"SAVRAN", bytes(range(55)), b"The quick brown fox jumps over the lazy dog"]


def block(m):
    p = m + b"\x80" + b"\x00" * ((55 - len(m)) % 64) + struct.pack(">Q", 8 * len(m))
    assert len(p) == 64
    return list(struct.unpack(">16I", p))


def main():
    ok = True
    with tempfile.TemporaryDirectory() as t:
        with open(os.path.join(t, "tb.sv"), "w") as f:
            f.write("module tb; reg [255:0] st; reg [511:0] win; reg [31:0] hkw; wire bad;\n"
                    "eq1_round #(.R(64), .START(0)) u (.st(st), .win(win), .hkw(hkw), .bad(bad));\n"
                    "initial begin if (!$value$plusargs(\"ST=%h\", st)) $finish; void'($value$plusargs(\"W=%h\", win));\n"
                    "void'($value$plusargs(\"HK=%h\", hkw)); #1 $display(\"%h %0d\", u.st_ref, bad); $finish; end endmodule\n")
        subprocess.run(["iverilog", "-g2012", "-o", os.path.join(t, "s"), os.path.join(t, "tb.sv"), RTL,
                        os.path.join(D, "eq1_round.sv")], check=True)
        for m in MSGS:
            w = block(m)
            hk = (IV[7] + 0x428a2f98 + w[0]) & 0xFFFFFFFF
            st = "".join(f"{x:08x}" for x in IV)
            r = subprocess.run(["vvp", "-n", os.path.join(t, "s"), f"+ST={st}", "+W=" + "".join(f"{x:08x}" for x in w),
                                f"+HK={hk:08x}"], capture_output=True, text=True, check=True).stdout.split()
            ref = [int(r[0][8 * i:8 * i + 8], 16) for i in range(8)]
            dig = b"".join(struct.pack(">I", (a + b) & 0xFFFFFFFF) for a, b in zip(ref, IV))
            good = dig == hashlib.sha256(m).digest() and r[1] == "0"
            ok &= good
            print(f"{'OK ' if good else 'BAD'} len={len(m):2d} digest={dig.hex()[:16]}... bad={r[1]}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
