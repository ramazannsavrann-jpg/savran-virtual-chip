"""GF(2) linear maps as lists of row bitmasks: y_i = parity(row_i & x)."""
from __future__ import annotations

import random


def apply(rows, x):
    y = 0
    for i, r in enumerate(rows):
        y |= (bin(r & x).count("1") & 1) << i
    return y


def rank(rows):
    rows = list(rows)
    r = 0
    for bit in reversed(range(max(rows).bit_length() if rows and max(rows) else 0)):
        piv = next((i for i in range(r, len(rows)) if rows[i] >> bit & 1), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and rows[i] >> bit & 1:
                rows[i] ^= rows[r]
        r += 1
    return r


def invertible(rows, n):
    return len(rows) == n and rank(rows) == n


def random_invertible(n, rng: random.Random):
    while True:
        rows = [rng.randrange(1 << n) for _ in range(n)]
        if invertible(rows, n):
            return rows


def identity(n):
    return [1 << i for i in range(n)]


def elementary_mutation(rows, rng: random.Random):
    """Row add, row swap or column swap: keeps the map invertible."""
    rows = list(rows)
    n = len(rows)
    op = rng.choice(["add", "swap", "col"])
    i, j = rng.sample(range(n), 2)
    if op == "add":
        rows[i] ^= rows[j]
    elif op == "swap":
        rows[i], rows[j] = rows[j], rows[i]
    else:
        def sw(r):
            bi, bj = r >> i & 1, r >> j & 1
            if bi != bj:
                r ^= (1 << i) | (1 << j)
            return r
        rows = [sw(r) for r in rows]
    return rows


def affine_terms(rows, fixed_x, var_bits):
    """For y = rows * x with x = fixed_x | (v placed on var_bits), return per output bit
    (mask over v, constant) so that y_i = parity(mask_i & v) ^ const_i."""
    out = []
    for r in rows:
        const = bin(r & fixed_x).count("1") & 1
        mask = 0
        for vi, b in enumerate(var_bits):
            if r >> b & 1:
                mask |= 1 << vi
        out.append((mask, const))
    return out
