"""Unit tests for Stratum/coinbase helpers and pool share validation (no bitcoind needed)."""

import os
import struct
import sys

sys.path.insert(0, os.path.dirname(__file__))
import btc_utils as bu  # noqa: E402
from stratum_pool import Pool  # noqa: E402


def test_script_num_bip34():
    assert bu.script_num(1) == b"\x51"
    assert bu.script_num(16) == b"\x60"
    assert bu.script_num(17) == b"\x01\x11"
    assert bu.script_num(128) == b"\x02\x80\x00"
    assert bu.script_num(840000) == b"\x03\x40\xd1\x0c"


def test_swap_words_roundtrip():
    b = bytes(range(32))
    assert bu.swap_words(bu.swap_words(b)) == b
    assert bu.swap_words(b)[:4] == bytes([3, 2, 1, 0])


def test_merkle_branch_matches_full_tree():
    txids = [bu.dsha(bytes([i])) for i in range(1, 6)]
    cb = bu.dsha(b"coinbase")
    level = [cb] + txids
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [bu.dsha(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
    assert bu.merkle_root(cb, bu.merkle_branch(txids)) == level[0]


def test_genesis_header_hash_with_helpers():
    h = bu.build_header(1, b"\x00" * 32,
                        bytes.fromhex("4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b")[::-1],
                        1231006505, 0x1D00FFFF, 2083236893)
    assert bu.dsha(h)[::-1].hex() == "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"


class FakeRPC:
    def __init__(self):
        self.blocks = []

    def call(self, method, *params):
        if method == "submitblock":
            self.blocks.append(params[0])
            return None
        raise AssertionError(method)


def make_pool_with_job(difficulty):
    pool = Pool(FakeRPC(), b"\x51", difficulty, 0)
    cb1, cb2 = bu.coinbase_parts(1, 50 * 10**8, b"\x51", 4, 4)
    pool.jobs["1"] = {"id": "1", "prevhash_internal": b"\x11" * 32, "coinb1": cb1, "coinb2": cb2,
                      "branch": [], "version": 0x20000000, "nbits": 0x207FFFFF, "ntime": 1700000000,
                      "net_target": bu.bits_to_target(0x207FFFFF), "height": 1}
    return pool


def find_nonce(pool, en1, en2, want_valid):
    job = pool.jobs["1"]
    root = bu.merkle_root(bu.dsha(job["coinb1"] + en1 + en2 + job["coinb2"]), [])
    for n in range(100000):
        h = bu.hash_int(bu.build_header(job["version"], job["prevhash_internal"], root, job["ntime"], job["nbits"], n))
        if (h <= pool.share_target) == want_valid:
            return n
    raise AssertionError("no nonce found")


def test_pool_accepts_valid_and_rejects_bad_and_duplicate():
    pool = make_pool_with_job(difficulty=1e-7)
    en1, en2 = b"\xaa\xbb\xcc\xdd", b"\x00\x00\x00\x07"
    good = find_nonce(pool, en1, en2, True)
    bad = find_nonce(pool, en1, en2, False)
    params = ["w", "1", en2.hex(), f"{1700000000:08x}"]
    assert pool.check_share(en1, params + [f"{good:08x}"]) == (True, "ok")
    assert pool.check_share(en1, params + [f"{good:08x}"]) == (False, "duplicate")
    assert pool.check_share(en1, params + [f"{bad:08x}"]) == (False, "low-difficulty")
    assert pool.check_share(en1, ["w", "99", en2.hex(), f"{1700000000:08x}", "00000000"]) == (False, "stale-job")
    assert len(pool.rpc.blocks) == 1  # the valid share also met the (regtest) network target
