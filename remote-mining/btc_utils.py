"""Bitcoin data structures shared by the SAVRAN Stratum pool and client.

Coinbase building (BIP34 height), merkle root from a Stratum merkle branch, Stratum V1 field
encodings (prevhash word swap, big-endian version/nbits/ntime), share/difficulty targets.
"""

from __future__ import annotations

import hashlib
import struct

DIFF1_TARGET = 0xFFFF << 208  # Bitcoin difficulty-1 target used by pools


def dsha(b: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def varint(n: int) -> bytes:
    if n < 0xFD:
        return bytes([n])
    if n <= 0xFFFF:
        return b"\xfd" + struct.pack("<H", n)
    if n <= 0xFFFFFFFF:
        return b"\xfe" + struct.pack("<I", n)
    return b"\xff" + struct.pack("<Q", n)


def script_num(n: int) -> bytes:
    """CScript() << n, as BIP34 expects (OP_1..OP_16 for small heights)."""
    if n == 0:
        return b"\x00"
    if 1 <= n <= 16:
        return bytes([0x50 + n])
    data = bytearray()
    v = n
    while v:
        data.append(v & 0xFF)
        v >>= 8
    if data[-1] & 0x80:
        data.append(0)
    return bytes([len(data)]) + bytes(data)


def coinbase_parts(height: int, value_sat: int, script_pubkey: bytes,
                   extranonce1_size: int, extranonce2_size: int, tag: bytes = b"/SAVRAN/") -> tuple[bytes, bytes]:
    """Return (coinb1, coinb2): coinbase = coinb1 + extranonce1 + extranonce2 + coinb2."""
    height_push = script_num(height)
    script_len = len(height_push) + extranonce1_size + extranonce2_size + 1 + len(tag)
    coinb1 = (
        struct.pack("<I", 1)                 # version
        + b"\x01"                            # one input
        + b"\x00" * 32 + b"\xff\xff\xff\xff"  # null prevout
        + varint(script_len)
        + height_push
    )
    coinb2 = (
        bytes([len(tag)]) + tag               # push of the tag after the extranonces
        + b"\xff\xff\xff\xff"                 # sequence
        + b"\x01"                             # one output
        + struct.pack("<Q", value_sat)
        + varint(len(script_pubkey)) + script_pubkey
        + b"\x00\x00\x00\x00"                 # locktime
    )
    return coinb1, coinb2


def merkle_branch(txids_internal: list[bytes]) -> list[bytes]:
    """Stratum merkle branch for a coinbase placed at index 0, given the other txids (internal order)."""
    branch = []
    level = [b"\x00" * 32] + list(txids_internal)  # placeholder for coinbase
    while len(level) > 1:
        branch.append(level[1])
        if len(level) % 2:
            level.append(level[-1])
        level = [dsha(level[i] + level[i + 1]) for i in range(0, len(level), 2)]
        level[0] = b"\x00" * 32
    return branch


def merkle_root(coinbase_txid: bytes, branch: list[bytes]) -> bytes:
    h = coinbase_txid
    for b in branch:
        h = dsha(h + b)
    return h


def swap_words(b: bytes) -> bytes:
    """Reverse the bytes inside every 4-byte word (Stratum V1 prevhash encoding)."""
    return b"".join(b[i:i + 4][::-1] for i in range(0, len(b), 4))


def build_header(version: int, prevhash_internal: bytes, merkle_internal: bytes,
                 ntime: int, nbits: int, nonce: int) -> bytes:
    return (struct.pack("<I", version) + prevhash_internal + merkle_internal
            + struct.pack("<III", ntime, nbits, nonce))


def bits_to_target(bits: int) -> int:
    return (bits & 0x007FFFFF) << (8 * ((bits >> 24) - 3))


def difficulty_to_target(diff: float) -> int:
    return int(DIFF1_TARGET / diff)


def hash_int(header: bytes) -> int:
    return int.from_bytes(dsha(header)[::-1], "big")
