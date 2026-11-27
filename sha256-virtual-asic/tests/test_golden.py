import hashlib
import os
import random
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "golden"))

import sha256_golden as g  # noqa: E402

GENESIS = dict(
    version=1,
    prev_hash_hex="00" * 32,
    merkle_root_hex="4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b",
    timestamp=1231006505,
    bits=0x1D00FFFF,
    nonce=2083236893,
)
GENESIS_HASH = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"


def genesis_header(nonce=GENESIS["nonce"]):
    p = dict(GENESIS, nonce=nonce)
    return g.build_header(**p)


# ------------------------------------------------------------ SHA-256 core

def test_nist_vectors():
    assert g.sha256(b"").hex() == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    assert g.sha256(b"abc").hex() == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    two_block = b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"
    assert g.sha256(two_block).hex() == "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"


def test_random_messages_match_hashlib():
    rng = random.Random(1)
    for _ in range(300):
        msg = bytes(rng.getrandbits(8) for _ in range(rng.randint(0, 200)))
        assert g.sha256(msg) == hashlib.sha256(msg).digest()
        assert g.sha256d(msg) == hashlib.sha256(hashlib.sha256(msg).digest()).digest()


# ------------------------------------------------------------ Bitcoin

def test_genesis_block_hash():
    header = genesis_header()
    assert len(header) == 80
    assert g.block_hash_hex(header) == GENESIS_HASH


def test_midstate_path_equals_full_hash():
    header = genesis_header()
    mid = g.midstate(header)
    assert g.sha256d_from_midstate(mid, header[64:76], GENESIS["nonce"]) == g.sha256d(header)


def test_scan_finds_genesis_nonce():
    n = GENESIS["nonce"]
    assert g.scan_nonces(genesis_header(), n - 200, 400) == [n]


# ------------------------------------------------------------ Early reject

def test_h7_after_round60_equals_final_h7():
    rng = random.Random(7)
    for _ in range(200):
        header = bytes(rng.getrandbits(8) for _ in range(80))
        mid = g.midstate(header)
        nonce = rng.getrandbits(32)
        digest = g.sha256d_from_midstate(mid, header[64:76], nonce)
        h7_final = struct.unpack(">8I", digest)[7]
        assert g.second_hash_h7_after_round60(mid, header[64:76], nonce) == h7_final


def test_early_reject_never_drops_a_valid_share():
    """Property: meets_target => H7 == 0, whenever target < 2**224."""
    header = genesis_header()
    target = g.bits_to_target(GENESIS["bits"])
    assert g.early_reject_allowed(target)
    mid = g.midstate(header)
    digest = g.sha256d(header)
    assert g.meets_target(digest, target)
    assert g.second_hash_h7_after_round60(mid, header[64:76], GENESIS["nonce"]) == 0


def test_early_reject_is_not_sufficient():
    """H7 == 0 alone must not be treated as a valid share: full compare stays."""
    tight_target = 1  # practically impossible to meet
    header = genesis_header()
    digest = g.sha256d(header)
    assert struct.unpack(">8I", digest)[7] == 0
    assert not g.meets_target(digest, tight_target)


def test_early_reject_disabled_for_easy_targets():
    assert not g.early_reject_allowed(1 << 224)
    assert g.early_reject_allowed((1 << 224) - 1)
