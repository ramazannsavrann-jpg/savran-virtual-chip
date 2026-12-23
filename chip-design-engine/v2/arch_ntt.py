"""Architecture genome for a memory-based ML-KEM forward-NTT unit, and its exact static analysis.

Genome (JSON):
  P     lanes (parallel butterflies), power of two, 1..32
  W     coefficients per memory word (1..2P): 2P/W physical banks, each W*12 bits wide
  T     8x8 invertible GF(2) map: address -> (slot bits = rows[0:w], bank bits = rows[w:p+1],
        row-address bits = rows[p+1:]). The map is global (data stays in place across layers), so it must
        be conflict-free in every layer: each cycle the 2P coefficients hit distinct (bank, slot) pairs and
        every bank is accessed at a single row.
  carry 1 = bank indices computed once at issue and carried down the pipeline in registers; 0 = recomputed
  xbar  "andor" (compare-and-OR crossbar) or "mux" (index-driven mux trees, inverse map computed by the engine)
  zrom  "case" (per-lane twiddle logic indexed by (layer, cycle)) or "table" (one shared 128-entry ROM, per-lane
        index from an engine-derived affine map, registered read)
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


def w_of(g):
    return g.get("W", 1).bit_length() - 1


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
    sw = w_of(g)
    bad = 0
    for c in range(C):
        acc = [bank_local(g, addr(g, L, c, k, s)) for k in range(P) for s in (0, 1)]
        bad += 2 * P - len({v for v, _ in acc})
        rows = {}
        for v, r in acc:
            rows.setdefault(v >> sw, set()).add(r)
        bad += sum(len(x) - 1 for x in rows.values())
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
    """Number of (layer, source, bank-id bit) routing selects that change from cycle to cycle.
    Fewer dynamic bits = narrower crossbar select logic; 0 would mean static wiring in every layer."""
    P = g["P"]
    C = 128 // P
    n = 0
    for L in range(LAYERS):
        for k in range(P):
            for s in (0, 1):
                b0 = bank_local(g, addr(g, L, 0, k, s))[0]
                var = 0
                for c in range(1, C):
                    var |= bank_local(g, addr(g, L, c, k, s))[0] ^ b0
                n += bin(var).count("1")
    return n


def address_terms(g):
    """Static proxy for address/routing/twiddle-index logic: total number of cycle-bit literals in the affine
    (bank, row, twiddle-index) functions over all layers and lanes. Bit permutations score low, dense XOR maps high."""
    P = g["P"]
    p = p_of(g)
    cw = 7 - p
    n = 0
    for L in range(LAYERS):
        for k in range(P):
            for s in (0, 1):
                a0 = addr(g, L, 0, k, s)
                f0 = gf2.apply(g["T"], a0)
                for t in range(cw):
                    n += bin(gf2.apply(g["T"], addr(g, L, 1 << t, k, s)) ^ f0).count("1")
            b0 = gf2.apply(g["S"][L], k) >> (7 - L)
            for t in range(cw):
                n += bin((gf2.apply(g["S"][L], ((1 << t) << p) | k) >> (7 - L)) ^ b0).count("1")
    return n


def valid(g):
    W = g.get("W", 1)
    if W & (W - 1) or not 1 <= W <= 2 * g["P"]:
        return False, "W must be a power of two in 1..2P"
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
    key = {k: g.get(k) for k in ("P", "W", "T", "S", "red", "pipe", "gap", "carry", "xbar", "zrom")}
    return hashlib.sha1(json.dumps(key, sort_keys=True).encode()).hexdigest()[:16]


def cols_to_rows(cols, n=7):
    return [sum(((cols[j] >> i) & 1) << j for j in range(len(cols))) for i in range(n)]


def rows_to_cols(rows, n=7):
    return [sum(((rows[i] >> j) & 1) << i for i in range(len(rows))) for j in range(n)]


def _inverse(rows, n=8):
    """Inverse of an invertible GF(2) map given as row masks (Gauss-Jordan on [A | I])."""
    aug = [(rows[i], 1 << i) for i in range(n)]
    for col in range(n):
        piv = next(i for i in range(col, n) if aug[i][0] >> col & 1)
        aug[col], aug[piv] = aug[piv], aug[col]
        for i in range(n):
            if i != col and aug[i][0] >> col & 1:
                aug[i] = (aug[i][0] ^ aug[col][0], aug[i][1] ^ aug[col][1])
    return [aug[i][1] for i in range(n)]


def construct_layer(g, L, rng, keep_c_cols=None, tries=200, prefer_static=False):
    """Constructive conflict-free schedule for layer L.
    In y = T*a coordinates the 2P addresses of one cycle form a coset of a (p+1)-dim subspace Y that must
    contain the butterfly-partner direction y_m = T*e_m, map onto all (bank, slot) pairs, and meet the
    bank-kernel only in slot directions (one row per bank). Y is built directly with that structure, pulled
    back through T^-1, and its part with address bit m = 0 gives the lane columns of the schedule."""
    p = p_of(g)
    sw = w_of(g)
    nb = p + 1 - sw
    m = 7 - L
    T = g["T"]
    Ti = _inverse(T)
    ym = gf2.apply(T, 1 << m)
    beta = (ym >> sw) & ((1 << nb) - 1)
    rho = ym >> (p + 1)
    if beta == 0 and rho != 0:
        return False
    for _ in range(tries):
        Y = [1 << i for i in range(sw)]
        ws = []
        for j in range(nb):
            ws.append((1 << (sw + j)) | rng.randrange(1 << sw) | (rng.randrange(1 << (7 - p)) << (p + 1)))
        if beta:
            js = [j for j in range(nb) if beta >> j & 1]
            j0 = rng.choice(js)
            acc = rho
            for j in js:
                if j != j0:
                    acc ^= ws[j] >> (p + 1)
            ws[j0] = (ws[j0] & ((1 << (p + 1)) - 1)) | (acc << (p + 1))
        Y += ws
        V = [gf2.apply(Ti, y) for y in Y]
        proj = [v & ~(1 << m) for v in V]
        lanes = []
        for _k in range(40):
            if len(lanes) == p:
                break
            comb = 0
            for v in proj:
                if rng.random() < 0.5:
                    comb ^= v
            if comb and gf2.rank([*lanes, comb]) == len(lanes) + 1:
                lanes.append(comb)
        if len(lanes) < p:
            continue
        cols = [(u & ((1 << m) - 1)) | ((u >> (m + 1)) << m) for u in lanes]
        cands = list(keep_c_cols or [])
        if prefer_static:
            # cycle directions that do not change the (bank, slot) id keep the crossbar static in this layer
            Mv = T[:p + 1]
            ker = [u for u in range(1, 128) if gf2.apply(Mv, ins0(u, m)) == 0]
            rng.shuffle(ker)
            cands = ker + cands
        guard = 0
        while len(cols) < 7 and guard < 500:
            guard += 1
            u = cands.pop(0) if cands else rng.randrange(1, 128)
            if gf2.rank(cols + [u]) == len(cols) + 1:
                cols.append(u)
        if len(cols) < 7:
            continue
        g["S"][L] = cols_to_rows(cols)
        if layer_conflicts(g, L) == 0:
            return True
    return False


def t_admissible(g):
    """Necessary condition on T for every layer: the partner direction must change bank, or stay in one row."""
    p, sw = p_of(g), w_of(g)
    nb = p + 1 - sw
    for L in range(LAYERS):
        ym = gf2.apply(g["T"], 1 << (7 - L))
        if ((ym >> sw) & ((1 << nb) - 1)) == 0 and (ym >> (p + 1)) != 0:
            return False
    return True


def repair_layer(g, L, rng, tries=400, start=None, prefer_static=False):
    keep = rows_to_cols(start)[p_of(g):] if start is not None else None
    return construct_layer(g, L, rng, keep_c_cols=keep, tries=tries, prefer_static=prefer_static)


def random_genome(rng: random.Random, P=None, red=None, W=None):
    P = P or rng.choice([1, 2, 4, 8, 16, 32])
    W = W or rng.choice([w for w in (1, 2, 4) if w <= 2 * P])
    for _ in range(400):
        sparse = rng.random() < 0.5
        T0 = gf2.identity(8)
        if sparse:
            rng.shuffle(T0)
            for _x in range(rng.randint(0, 3)):
                T0 = gf2.elementary_mutation(T0, rng)
        else:
            T0 = gf2.random_invertible(8, rng)
        g = {"P": P, "W": W, "T": T0, "S": [gf2.identity(7) for _ in range(LAYERS)],
             "red": red, "pipe": [rng.randint(0, 1) for _ in range(3)], "gap": rng.choice(["min", "safe"]),
             "carry": rng.randint(0, 1), "xbar": rng.choice(["andor", "mux"]),
             "zrom": rng.choice(["case", "table"])}
        for _t in range(5000):
            if t_admissible(g):
                break
            g["T"] = gf2.elementary_mutation(g["T"], rng) if sparse and _t < 2000 else gf2.random_invertible(8, rng)
        else:
            continue
        ps = rng.random() < 0.5
        if all(repair_layer(g, L, rng, prefer_static=ps) for L in range(LAYERS)):
            return g
    raise RuntimeError("no conflict-free genome found")
