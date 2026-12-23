"""Golden model for the ML-KEM (FIPS 203) number-theoretic transform.

Written straight from FIPS 203 (August 2024): Algorithm 9 (NTT), Algorithm 10 (NTT^-1),
Algorithms 11/12 (MultiplyNTTs / BaseCaseMultiply), Appendix A (zeta tables).
It is independent of the hardware generator: the generator never imports this file.
"""
from __future__ import annotations

Q = 3329
N = 256
ZETA = 17  # primitive 256-th root of unity mod q


def bitrev7(i: int) -> int:
    return int(f"{i:07b}"[::-1], 2)


ZETAS = [pow(ZETA, bitrev7(i), Q) for i in range(128)]           # zeta^BitRev7(i)
GAMMAS = [pow(ZETA, 2 * bitrev7(i) + 1, Q) for i in range(128)]  # zeta^(2 BitRev7(i)+1)


def ntt(f: list[int]) -> list[int]:
    """FIPS 203 Algorithm 9."""
    f = list(f)
    i = 1
    length = 128
    while length >= 2:
        for start in range(0, N, 2 * length):
            z = ZETAS[i]
            i += 1
            for j in range(start, start + length):
                t = (z * f[j + length]) % Q
                f[j + length] = (f[j] - t) % Q
                f[j] = (f[j] + t) % Q
        length //= 2
    return f


def intt(f: list[int]) -> list[int]:
    """FIPS 203 Algorithm 10."""
    f = list(f)
    i = 127
    length = 2
    while length <= 128:
        for start in range(0, N, 2 * length):
            z = ZETAS[i]
            i -= 1
            for j in range(start, start + length):
                t = f[j]
                f[j] = (t + f[j + length]) % Q
                f[j + length] = (z * (f[j + length] - t)) % Q
        length *= 2
    return [(x * 3303) % Q for x in f]


def multiply_ntts(f: list[int], g: list[int]) -> list[int]:
    """FIPS 203 Algorithms 11 and 12."""
    h = [0] * N
    for i in range(128):
        a0, a1, b0, b1 = f[2 * i], f[2 * i + 1], g[2 * i], g[2 * i + 1]
        h[2 * i] = (a0 * b0 + a1 * b1 * GAMMAS[i]) % Q
        h[2 * i + 1] = (a0 * b1 + a1 * b0) % Q
    return h


def negacyclic_mul(f: list[int], g: list[int]) -> list[int]:
    """Schoolbook product in Z_q[X]/(X^256 + 1); independent check of the NTT."""
    h = [0] * N
    for i in range(N):
        for j in range(N):
            k = i + j
            if k < N:
                h[k] += f[i] * g[j]
            else:
                h[k - N] -= f[i] * g[j]
    return [x % Q for x in h]
