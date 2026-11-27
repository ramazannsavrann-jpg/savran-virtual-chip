---
name: sha256-asic-design
description: SHA-256 / SHA-256d and Bitcoin mining details for SAVRAN RTL work - header layout, midstate, nonce position, early reject, target comparison, Stratum. Use when designing, testing or reviewing the SHA-256 virtual ASIC.
---

# SHA-256d for SAVRAN

- Golden model: `sha256-virtual-asic/golden/sha256_golden.py`. All RTL must match it.
- Header: 80 bytes, little-endian fields: version, prev hash (reversed), merkle root (reversed), time, bits, nonce.
- Block 1 = header[0:64] -> midstate (constant per job). Block 2 = header[64:76] + nonce + padding.
- Per nonce: 2 compressions (block 2 from midstate, then SHA-256 of the 32-byte digest).
- Nonce is word W3 of block 2: rounds 0..2 and W terms not depending on W3 are per-job constants.
- Second hash input is 32 bytes: W8..W15 are constant padding.
- Validity: `int.from_bytes(digest[::-1], "big") <= target`, target from `bits`.
- Early reject: only if target < 2^224; reject when `e60 + 0x5BE0CD19 != 0`; survivors still need the
  full 256-bit compare. Proof: `docs/decisions/ADR-007-early-reject.md`.
- Test vector: genesis block, nonce 2083236893, hash 000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f.
- Stratum V1: mining.subscribe / authorize / notify / submit (JSON-RPC over TCP). Test only on Bitcoin Core regtest;
  never submit simulated shares to a real pool.
