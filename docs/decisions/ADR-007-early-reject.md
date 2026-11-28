# ADR-007: Early reject in SHA-256d must be mathematically equivalent to the 256-bit target check

Status: accepted (2026-11-27)

## Context
Mining cores skip the last rounds of the second SHA-256 for nonces that cannot win.
A wrong filter silently drops valid shares, so the rule must be proven, not assumed.

## Facts
1. Bitcoin compares the SHA-256d digest as a 256-bit **little-endian** integer:
   `hash_int = int.from_bytes(digest[::-1], "big")`. Valid iff `hash_int <= target`.
2. The 32 most significant bits of `hash_int` are digest bytes 28..31, i.e. the final
   state word `H7` byte-swapped. `H7 == 0` iff those 32 bits are zero.
3. In the second compression `h63 = g62 = f61 = e60`, so `H7 = e60 + 0x5BE0CD19`
   is known after round 60.

Feed-forward is included: the final word is `H7 = h63 + IV7`, and the second SHA-256 is a
single block starting from the standard IV, so `IV7 = 0x5BE0CD19` is a constant. An internal
state word is never used as a digest word without this addition.

Note on what can be skipped: only the last 3 of 64 rounds of the second hash (H7 is fixed after
round 60, H6 after 61, H5 after 62). Expected saving is about 3 of 128 rounds per nonce (~2%);
it is a small optimization, not a breakthrough.

## Status
- Proven and tested in the golden model (2026-11-27).
- NOT yet an accepted RTL feature: needs the RTL implementation, a formal property
  (`valid_share -> !rejected`) and golden-model comparison first.

## Decision
- Early reject = "discard nonce if `e60 + 0x5BE0CD19 != 0`".
- Allowed only when `target < 2^224`. Then `hash_int <= target` implies the top 32 bits
  are zero, so the filter never discards a valid share (necessary condition).
- The filter is **not sufficient**: every surviving nonce goes through the full 256-bit
  comparison (in RTL or in the host) before it is reported as a share.
- For `target >= 2^224` the filter is disabled (hardware flag driven by the target).

## Verification
- `test_h7_after_round60_equals_final_h7`: 200 random headers/nonces.
- `test_early_reject_never_drops_a_valid_share`: genesis block.
- `test_early_reject_is_not_sufficient`: H7 == 0 but tight target fails the full check.
- `test_early_reject_disabled_for_easy_targets`.
- Next: SymbiYosys property in RTL: `valid_share -> !rejected` for all inputs.

## Also to re-check at RTL level (open)
- Nonce precompute: nonce is W3 of block 2, so rounds 0..2 and W-schedule terms not
  depending on W3 are per-job constants. Each precomputed term gets an equivalence test.
- Output byte order of the reported nonce and hash (little-endian) against Stratum.

## Amendment 2026-11-27 (audit EXP-0007)
- SAVRAN Miner Core v1 implements the filter in RTL (`found` when e60 + IV7 == 0). It is a candidate flag only;
  the host must do the full 256-bit `hash <= target` compare (equality valid).
- Accepted restriction: the hardware core is specified for target < 2^224 only (pool difficulty >= 1, mainnet,
  testnet). Easier targets (regtest bits 0x207fffff, difficulty < 1) use the software backend, which disables
  the filter automatically.
- Formal property `valid_share -> !rejected` is deferred: the identity H7 = e60 + IV7 is proven in this ADR and
  checked bit-exact in simulation (golden model, >1,900 consecutive outputs incl. genesis and nonce wrap).
  A SymbiYosys proof is planned before any tape-out.

## Amendment 2026-11-28 (EXP-ER1): formal proof done
- SymbiYosys (ABC PDR, complete, no assumptions) with free state after round 60, free message window, free
  h+K+W and free target: `valid_share -> !rejected` for target < 2^224, where the digest is formed with an
  independent FIPS 180-4 reference for rounds 61..63; plus RTL `sha256_rounds_m` == reference (TIE),
  h63 == e60 and H7 == e60 + IV7. Both covers reached over free inputs (not vacuous; filter not sufficient).
  Six mutants (drop round 60, target < 2^225, f60, IV6, no feed-forward, wrong K62) fail on their property.
- Link to the miners (v1, AB, JC): same `e60 + IV7` expression by inspection; state after round 60 by simulation.
- Files: `formal/er1/` (`run.sh`, local only), report `docs/benchmarks/2026-11-28-exp-er1-early-reject-formal.md`.
- Still open: nonce-precompute terms (W16, W17, w18, hkw3) equivalence; `sha256d_miner_da` not covered.
