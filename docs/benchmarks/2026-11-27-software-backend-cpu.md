# Software backend: SHA-256d hash rate on a real CPU

Experiment id: EXP-0002 · Date: 2026-11-27 · Code: `software-backend/cpp/sha256d_engine.cpp`
Machine (measured): Intel Xeon @ 2.10 GHz, 2 vCPUs (cloud container), g++ 13.3 `-O3 -msha -msse4.1`.
Correctness: FUNCTIONAL — scalar and SHA-NI both match the golden model on 501 compressions and find the
genesis nonce; early reject is used only when target < 2^224 (ADR-007), full 256-bit compare after.
Reproduce: `./sha256d_engine bench 5 <threads> <impl>` (hashes a fixed test header; no pool connection).

| Implementation | Threads | SHA-256d hashes/s (measured on this machine) |
| --- | --- | --- |
| Python golden model (pure Python) | 1 | 3,031 |
| Python hashlib | 1 | 756,799 |
| C++ scalar | 1 | 1,669,915 |
| C++ scalar | 2 | 3,306,752 |
| C++ SHA-NI | 1 | 8,116,225 |
| C++ SHA-NI | 2 | **15,962,366** |

Context (not a SAVRAN result): Antminer S21 XP vendor spec 270 TH/s, i.e. about 16.9 million times this
2-vCPU figure. One difficulty-1 share needs on average 2^32 hashes = about 4.5 minutes at 16 MH/s;
real pools usually set much higher minimum difficulty, so first share tests run on regtest/testnet.

Next: Stratum V1 client on Bitcoin Core regtest; GPU kernel later; multi-buffer SIMD (AVX2, 8 lanes) for
non-SHA-NI CPUs.
