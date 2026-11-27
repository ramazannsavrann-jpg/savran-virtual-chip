"""Software backend must match the golden model bit for bit (scalar and SHA-NI)."""

import os
import random
import struct
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sha256-virtual-asic", "golden"))
import sha256_golden as g  # noqa: E402

SRC = os.path.join(HERE, "cpp", "sha256d_engine.cpp")
BIN = os.path.join(HERE, "cpp", "sha256d_engine")

GENESIS = g.build_header(1, "00" * 32,
                         "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b",
                         1231006505, 0x1D00FFFF, 2083236893)


def has_shani():
    try:
        return " sha_ni" in open("/proc/cpuinfo").read()
    except OSError:
        return False


IMPLS = ["scalar"] + (["shani"] if has_shani() else [])


@pytest.fixture(scope="session", autouse=True)
def build():
    flags = ["-O3", "-std=c++17", "-pthread"] + (["-msha", "-msse4.1"] if has_shani() else [])
    subprocess.run(["g++", *flags, SRC, "-o", BIN], check=True)


@pytest.mark.parametrize("impl", IMPLS)
def test_compress_matches_golden(impl):
    rng = random.Random(11)
    cases = [(list(g.H0), g.pad(b"abc"))]
    for _ in range(500):
        cases.append(([rng.getrandbits(32) for _ in range(8)], bytes(rng.getrandbits(8) for _ in range(64))))
    stdin = "".join(struct.pack(">8I", *s).hex() + " " + b.hex() + "\n" for s, b in cases)
    out = subprocess.run([BIN, "compress", impl], input=stdin, capture_output=True, text=True, check=True)
    got = out.stdout.split()
    assert len(got) == len(cases)
    for (s, b), hx in zip(cases, got):
        assert hx == struct.pack(">8I", *g.compress(list(s), b)).hex()


@pytest.mark.parametrize("impl", IMPLS)
def test_scan_finds_genesis_nonce(impl):
    n = 2083236893
    out = subprocess.run([BIN, "scan", GENESIS.hex(), str(n - 5000), "10000", impl, "2"],
                         capture_output=True, text=True, check=True)
    assert out.stdout.split() == [str(n)]


@pytest.mark.parametrize("impl", IMPLS)
def test_scan_agrees_with_golden_on_easy_target(impl):
    """Target >= 2^224 disables early reject; engine must still match the golden full compare."""
    header = bytearray(GENESIS)
    header[72:76] = struct.pack("<I", 0x2100FFFF)  # very easy target: top word non-zero
    header = bytes(header)
    expected = g.scan_nonces(header, 0, 300)
    out = subprocess.run([BIN, "scan", header.hex(), "0", "300", impl, "1"],
                         capture_output=True, text=True, check=True)
    assert sorted(int(x) for x in out.stdout.split()) == expected
    assert len(expected) > 0
