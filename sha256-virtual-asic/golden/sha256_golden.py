"""SAVRAN SHA-256 / SHA-256d golden model.

Bit-exact reference for the RTL. Every RTL variant must match this model.
Pure Python (no hashlib inside the core) so each round is visible and can be
compared against RTL waveforms; hashlib is used only in tests as a cross-check.
"""

from __future__ import annotations

import struct

MASK = 0xFFFFFFFF

K = [
    0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5, 0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
    0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3, 0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
    0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC, 0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
    0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7, 0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
    0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13, 0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
    0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3, 0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
    0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5, 0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
    0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208, 0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2,
]

H0 = [0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A, 0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19]


def _rotr(x: int, n: int) -> int:
    return ((x >> n) | (x << (32 - n))) & MASK


def message_schedule(block: bytes) -> list[int]:
    """Expand one 64-byte block into W[0..63]."""
    assert len(block) == 64
    w = list(struct.unpack(">16I", block))
    for t in range(16, 64):
        s0 = _rotr(w[t - 15], 7) ^ _rotr(w[t - 15], 18) ^ (w[t - 15] >> 3)
        s1 = _rotr(w[t - 2], 17) ^ _rotr(w[t - 2], 19) ^ (w[t - 2] >> 10)
        w.append((w[t - 16] + s0 + w[t - 7] + s1) & MASK)
    return w


def compress(state: list[int], block: bytes, trace: list | None = None) -> list[int]:
    """One SHA-256 compression (64 rounds). If trace is a list, per-round a..h is appended."""
    w = message_schedule(block)
    a, b, c, d, e, f, g, h = state
    for t in range(64):
        s1 = _rotr(e, 6) ^ _rotr(e, 11) ^ _rotr(e, 25)
        ch = (e & f) ^ (~e & g)
        t1 = (h + s1 + ch + K[t] + w[t]) & MASK
        s0 = _rotr(a, 2) ^ _rotr(a, 13) ^ _rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (s0 + maj) & MASK
        h, g, f, e, d, c, b, a = g, f, e, (d + t1) & MASK, c, b, a, (t1 + t2) & MASK
        if trace is not None:
            trace.append((a, b, c, d, e, f, g, h))
    return [(x + y) & MASK for x, y in zip(state, (a, b, c, d, e, f, g, h))]


def pad(message: bytes) -> bytes:
    length_bits = len(message) * 8
    padded = message + b"\x80"
    padded += b"\x00" * ((56 - len(padded) % 64) % 64)
    return padded + struct.pack(">Q", length_bits)


def sha256(message: bytes) -> bytes:
    state = list(H0)
    data = pad(message)
    for i in range(0, len(data), 64):
        state = compress(state, data[i : i + 64])
    return struct.pack(">8I", *state)


def sha256d(message: bytes) -> bytes:
    return sha256(sha256(message))


# ---------------------------------------------------------------- Bitcoin side

def build_header(version: int, prev_hash_hex: str, merkle_root_hex: str,
                 timestamp: int, bits: int, nonce: int) -> bytes:
    """80-byte header. Hashes are given in the usual display (big-endian) hex."""
    return (
        struct.pack("<I", version)
        + bytes.fromhex(prev_hash_hex)[::-1]
        + bytes.fromhex(merkle_root_hex)[::-1]
        + struct.pack("<III", timestamp, bits, nonce)
    )


def block_hash_hex(header: bytes) -> str:
    """Display form of the block hash (byte-reversed SHA-256d)."""
    return sha256d(header)[::-1].hex()


def bits_to_target(bits: int) -> int:
    exponent = bits >> 24
    mantissa = bits & 0x007FFFFF
    return mantissa << (8 * (exponent - 3))


def midstate(header: bytes) -> list[int]:
    """State after the first 64 header bytes; constant for a whole job."""
    return compress(list(H0), header[:64])


def sha256d_from_midstate(mid: list[int], tail12: bytes, nonce: int) -> bytes:
    """What a mining core computes per nonce: 2 compressions instead of 3.

    tail12 = header bytes 64..75 (end of merkle root, time, bits).
    """
    assert len(tail12) == 12
    block2 = tail12 + struct.pack("<I", nonce) + pad(b"\x00" * 80)[80:]
    first = struct.pack(">8I", *compress(mid, block2))
    second = struct.pack(">8I", *compress(list(H0), pad(first)))
    return second


# ---------------------------------------------------------------- Early reject
#
# Correctness argument (see docs/decisions/ADR-007-early-reject.md):
# 1. Bitcoin compares the digest as a 256-bit LITTLE-endian integer: hash_int =
#    int.from_bytes(digest[::-1], "big"). Its most significant 32 bits are digest
#    bytes 28..31, i.e. the final state word H7, byte-swapped.
# 2. If target < 2**224 (top 32 bits of target are zero), then hash_int <= target
#    implies those top 32 bits are zero, i.e. H7 == 0. So "reject if H7 != 0" can
#    never drop a valid share. It is a NECESSARY filter, not a sufficient one:
#    every survivor must still go through the full 256-bit comparison.
# 3. In the second compression, h after round 63 equals e after round 60
#    (h63 = g62 = f61 = e60), so H7 = e60 + H0[7] is known after 61 of 64 rounds
#    and the last 3 rounds can be skipped for rejected nonces.
# If target >= 2**224 the filter is NOT valid and must be disabled.

TOP_WORD_LIMIT = 1 << 224


def early_reject_allowed(target: int) -> bool:
    return target < TOP_WORD_LIMIT


def second_hash_h7_after_round60(mid: list[int], tail12: bytes, nonce: int) -> int:
    """H7 of the final hash computed from round 60 only (what RTL may do)."""
    block2 = tail12 + struct.pack("<I", nonce) + pad(b"\x00" * 80)[80:]
    first = struct.pack(">8I", *compress(mid, block2))
    trace: list = []
    compress(list(H0), pad(first), trace)
    e60 = trace[60][4]  # trace index t holds state after round t (0-based)
    return (e60 + H0[7]) & MASK


def meets_target(digest: bytes, target: int) -> bool:
    """The full, authoritative 256-bit comparison."""
    return int.from_bytes(digest[::-1], "big") <= target


def scan_nonces(header: bytes, start: int, count: int) -> list[int]:
    """Return nonces in [start, start+count) whose hash meets the header's target."""
    mid = midstate(header)
    tail12 = header[64:76]
    bits = struct.unpack("<I", header[72:76])[0]
    target = bits_to_target(bits)
    hits = []
    for nonce in range(start, start + count):
        digest = sha256d_from_midstate(mid, tail12, nonce)
        if int.from_bytes(digest[::-1], "big") <= target:
            hits.append(nonce)
    return hits
