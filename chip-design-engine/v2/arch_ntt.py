"""Architecture genome for a memory-based ML-KEM forward-NTT unit, and its exact static analysis.

Genome (JSON):
  P     lanes (parallel butterflies), power of two, 1..32
  T     8x8 invertible GF(2) map: address -> (bank bits = rows[0:p+1], local-address bits = rows[p+1:])
        The map is global (data stays in place across layers), so it must be conflict-free in every layer.
  S     per layer L (0..6): 7x7 invertible GF(2) map x=(c<<p)|k -> butterfly index b
        (which butterfly lane k executes in cycle c). Free per layer: the engine uses it to make
        banks conflict-free, to simplify routing and to remove pipeline stalls between layers.
  red   modular-reduction recipe (reduction.py), checked exhaustively before use
  pipe  [after multiply, after reduction, after add/sub] pipeline registers in the butterfly
  gap   "min" (exact hazard analysis decides the idle cycles between layers) or "safe" (always LAT)
Every value here is checked exactly (enumeration), never estimated.
"""
from __future__ import annotations

import hashlib
import json
import random

import gf2

Q = 3329
LAYERS = 7


def ins0(b, m):
    return ((b >> m) << (m + 1)) | (b & ((1 << m) - 1))


def lat(g):
    return 1 + sum(g["pipe"])


def p_of(g):
    return g["P"].bit_length() - 1


def addr(g, L, c, k, side):
    p = p_of(g)
    m = 7 - L
    b = gf2.apply(g["S"][L], (c << p) | k)
    return ins0(b, m) | (side << m)


def bank_local(g, a):
    nb = p_of(g) + 1
    return gf2.apply(g["T"][:nb], a), gf2.apply(g["T"][nb:], a)


def layer_conflicts(g, L):
    P = g["P"]
    C = 128 // P
    bad = 0
    for c in range(C):
        banks = {bank_local(g, addr(g, L, c, k, s))[0] for k in range(P) for s in (0, 1)}
        bad += 2 * P - len(banks)
    return bad


def read_cycle_map(g, L):
    P = g["P"]
    rc = {}
    for c in range(128 // P):
        for k in range(P):
            for s in (0, 1):
                rc[addr(g, L, c, k, s)] = c
    assert len(rc) == 256
    return rc


def gaps(g):
    C = 128 // g["P"]
    LAT = lat(g)
    if g["gap"] == "safe":
        return [LAT] * (LAYERS - 1)
    maps = [read_cycle_map(g, L) for L in range(LAYERS)]
    out = []
    for L in range(LAYERS - 1):
        need = max(maps[L][a] + LAT - C - maps[L + 1][a] + 1 for a in range(256))
        out.append(max(0, need))
    return out


def predicted_cycles(g):
    """Cycles from the start cycle to the done cycle, by the controller's construction (checked in SIM)."""
    return LAYERS * (128 // g["P"]) + sum(gaps(g)) + lat(g)


def routing_dynamic_bits(g):
    """Number of (layer, source, bank-bit) routing selects that change from cycle to cycle.
    0 means every layer is wired statically (cheap crossbar)."""
    P = g["P"]
    C = 128 // P
    n = 0
    for L in range(LAYERS):
        for k in range(P):
            for s in (0, 1):
                b0 = bank_local(g, addr(g, L, 0, k, s))[0]
                if any(bank_local(g, addr(g, L, c, k, s))[0] != b0 for c in range(C)):
                    n += 1
    return n


def valid(g):
    if not gf2.invertible(g["T"], 8):
        return False, "T not invertible"
    for L in range(LAYERS):
        if not gf2.invertible(g["S"][L], 7):
            return False, f"S[{L}] not invertible"
        b = layer_conflicts(g, L)
        if b:
            return False, f"bank conflict in layer {L} ({b})"
    return True, "conflict-free in all layers"


def signature(g):
    key = {k: g[k] for k in ("P", "T", "S", "red", "pipe", "gap")}
    return hashlib.sha1(json.dumps(key, sort_keys=True).encode()).hexdigest()[:16]


def cols_to_rows(cols, n=7):
    return [sum(((cols[j] >> i) & 1) << j for j in range(len(cols))) for i in range(n)]


def rows_to_cols(rows, n=7):
    return [sum(((rows[i] >> j) & 1) << i for i in range(len(rows))) for j in range(n)]


def construct_layer(g, L, rng, keep_c_cols=None, tries=400):
    """Constructive conflict-free schedule for layer L.
    Lane columns u_i are drawn so that {Mb*ins0(u_i)} + {Mb*e_m} is a basis of the bank space
    (this is exactly the conflict-free condition); cycle columns then complete an invertible map."""
    p = p_of(g)
    nb = p + 1
    m = 7 - L
    Mb = g["T"][:nb]
    side = gf2.apply(Mb, 1 << m)
    if side == 0:
        return False
    for _ in range(tries):
        basis = [side]
        lanes = []
        while len(lanes) < p:
            u = rng.randrange(1, 128)
            v = gf2.apply(Mb, ins0(u, m))
            if gf2.rank(basis + [v]) == len(basis) + 1:
                basis.append(v)
                lanes.append(u)
            elif rng.random() < 0.01:
                break
        if len(lanes) < p:
            continue
        cols = list(lanes)
        cands = list(keep_c_cols or [])
        while len(cols) < 7:
            u = cands.pop(0) if cands else rng.randrange(1, 128)
            if gf2.rank(cols + [u]) == len(cols) + 1:
                cols.append(u)
        g["S"][L] = cols_to_rows(cols)
        if layer_conflicts(g, L) == 0:
            return True
    return False


def repair_layer(g, L, rng, tries=400, start=None):
    keep = rows_to_cols(start)[p_of(g):] if start is not None else None
    return construct_layer(g, L, rng, keep_c_cols=keep, tries=tries)


def random_genome(rng: random.Random, P=None, red=None):
    P = P or rng.choice([1, 2, 4, 8, 16, 32])
    for _ in range(200):
        g = {"P": P, "T": gf2.random_invertible(8, rng), "S": [gf2.identity(7) for _ in range(LAYERS)],
             "red": red, "pipe": [rng.randint(0, 1) for _ in range(3)], "gap": rng.choice(["min", "safe"])}
        if all(layer_conflicts(g, L) == 0 or repair_layer(g, L, rng) for L in range(LAYERS)):
            return g
    raise RuntimeError("no conflict-free genome found")
