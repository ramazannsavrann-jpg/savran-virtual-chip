"""Modular-reduction circuits for q = 3329 as a small recipe IR.

A recipe maps the 24-bit product x = v * z (0 <= x <= (q-1)^2) to y in [0, q) with
y == x * scale^-1 (mod q). `scale` is 1 for exact reductions and R for Montgomery; the
generator pre-multiplies twiddles by `scale`, so the butterfly result is always v*z mod q.

Steps (unsigned values only):
  ("fold", s, c)     x = (x >> s) * c + (x mod 2^s)            needs c == 2^s (mod q)
  ("foldn", s, c, K) x = (x mod 2^s) + K*q - (x >> s) * c      needs -c == 2^s (mod q), K*q >= max(x>>s)*c
  ("barrett", k, mu) x = x - ((x * mu) >> k) * q
  ("mont", r)        x = (x + ((x * qinv) mod 2^r) * q) >> r,  qinv = -q^-1 mod 2^r
  ("csub", m)        if x >= m*q: x = x - m*q
The engine invents recipes (random fold sequences + automatic csub chain) and accepts one only
after an exhaustive check over the whole input domain (all (q-1)^2 + 1 products), which is a
proof by exhaustion for the recipe; the RTL emitted from the same recipe is then checked by
simulation against the independent golden NTT.
"""
from __future__ import annotations

import json
import random

import numpy as np

Q = 3329
XMAX = (Q - 1) ** 2


def _bound(steps, xmax=XMAX):
    """Upper bound of the value after each step (interval analysis, unsigned)."""
    b = xmax
    out = []
    for st in steps:
        op = st[0]
        if op == "fold":
            _, s, c = st
            b = (b >> s) * c + min(b, (1 << s) - 1)
        elif op == "foldn":
            _, s, c, K = st
            b = min(b, (1 << s) - 1) + K * Q
        elif op == "barrett":
            b = min(b, 3 * Q)  # checked exhaustively; bound refined by `exact_max`
        elif op == "mont":
            _, r = st
            b = (b + ((1 << r) - 1) * Q) >> r
        elif op == "csub":
            pass  # csub never increases the value
        out.append(b)
    return out


def evaluate(steps, x):
    """Bit-exact model of the recipe on a numpy int64 array."""
    x = x.astype(np.int64)
    for st in steps:
        op = st[0]
        if op == "fold":
            _, s, c = st
            x = (x >> s) * c + (x & ((1 << s) - 1))
        elif op == "foldn":
            _, s, c, K = st
            x = (x & ((1 << s) - 1)) + K * Q - (x >> s) * c
        elif op == "barrett":
            _, k, mu = st
            x = x - ((x * mu) >> k) * Q
        elif op == "mont":
            _, r = st
            qinv = (-pow(Q, -1, 1 << r)) % (1 << r)
            x = (x + ((x * qinv) & ((1 << r) - 1)) * Q) >> r
        elif op == "csub":
            _, m = st
            x = np.where(x >= m * Q, x - m * Q, x)
        if (x < 0).any():
            raise ValueError(f"negative intermediate after {st}")
    return x


def scale_of(steps):
    s = 1
    for st in steps:
        if st[0] == "mont":
            s = (s * pow(2, st[1], Q)) % Q
    return s


def exhaustive_check(steps):
    """Proof by exhaustion over x in [0, (q-1)^2]. Returns (ok, reason, per-step exact maxima)."""
    x = np.arange(XMAX + 1, dtype=np.int64)
    try:
        y = x
        maxima = []
        for st in steps:
            y = evaluate([st], y)
            maxima.append(int(y.max()))
    except ValueError as e:
        return False, str(e), []
    sc = scale_of(steps)
    want = (x * pow(sc, -1, Q)) % Q
    if not (y == want).all():
        bad = int(np.nonzero(y != want)[0][0])
        return False, f"mismatch at x={bad}: got {int(y[bad])}, want {int(want[bad])}", maxima
    return True, "exhaustive: all %d inputs" % (XMAX + 1), maxima


def csub_chain(bound):
    """Conditional subtractions that bring any value <= bound below q."""
    steps = []
    m = 1
    while m * Q * 2 <= bound:
        m *= 2
    while m >= 1:
        if bound >= m * Q:
            steps.append(("csub", m))
            bound = min(bound, max(bound - m * Q, m * Q - 1))
        m //= 2
    return steps


KNOWN = {
    # Published reductions, reproduced as recipes (not engine inventions).
    "barrett24": {"origin": "known: Barrett, k=24, mu=5039 (as in Caliptra Adams Bridge)",
                  "steps": [("barrett", 24, 5039)]},
    "mont16": {"origin": "known: Montgomery, R=2^16", "steps": [("mont", 16)]},
}


def complete(steps):
    """Append the csub chain the exact range needs; returns None if the recipe is invalid."""
    x = np.arange(XMAX + 1, dtype=np.int64)
    try:
        y = evaluate(steps, x)
    except ValueError:
        return None
    return steps + csub_chain(int(y.max()))


def random_fold_recipe(rng: random.Random, max_folds=3):
    """Engine invention: a random sequence of folds (positive or negated constants)."""
    steps = []
    bound = XMAX
    for _ in range(rng.randint(1, max_folds)):
        width = bound.bit_length()
        if width <= 13:
            break
        s = rng.randint(max(8, width - 12), width - 1)
        pos = pow(2, s, Q)
        neg = Q - pos
        if pos == (1 << s):
            continue  # identity fold
        if rng.random() < 0.5:
            steps.append(("fold", s, pos))
        else:
            K = -(-((bound >> s) * neg) // Q)
            steps.append(("foldn", s, neg, K))
        bound = _bound(steps)[-1]
    if bound > 4 * Q and rng.random() < 0.5:
        # small Barrett tail on the folded range: k and mu chosen by the engine, checked exhaustively
        k = bound.bit_length() + rng.randint(0, 4)
        steps.append(("barrett", k, (1 << k) // Q))
    return complete(steps)


def canon(steps):
    return json.dumps([list(s) for s in steps])


def verilog_module(name, steps):
    """Emit a combinational Verilog module y = recipe(x)."""
    ok, reason, maxima = exhaustive_check(steps)
    if not ok:
        raise ValueError(reason)
    lines = [f"module {name}(input [23:0] x, output [11:0] y);"]
    prev, pw = "x", 24
    for i, (st, mx) in enumerate(zip(steps, maxima)):
        w = max(1, mx.bit_length())
        op = st[0]
        n = f"s{i}"
        if op == "fold":
            _, s, c = st
            ww = max(w, pw) + 1
            lines.append(f"  wire [{ww-1}:0] {n}_f = ({prev} >> {s}) * {c} + ({prev} & {(1 << s) - 1});")
            expr = f"{n}_f[{w-1}:0]"
        elif op == "foldn":
            _, s, c, K = st
            ww = max(w, pw, (K * Q).bit_length()) + 1
            lines.append(f"  wire [{ww-1}:0] {n}_f = ({prev} & {(1 << s) - 1}) + {K * Q} - ({prev} >> {s}) * {c};")
            expr = f"{n}_f[{w-1}:0]"
        elif op == "barrett":
            _, k, mu = st
            ww = pw + mu.bit_length() + 1
            lines.append(f"  wire [{ww-1}:0] {n}_m = {prev} * {mu};")
            lines.append(f"  wire [{pw-1}:0] {n}_qh = {n}_m >> {k};")
            lines.append(f"  wire [{pw+12}:0] {n}_f = {prev} - {n}_qh * {Q};")
            expr = f"{n}_f[{w-1}:0]"
        elif op == "mont":
            _, r = st
            qinv = (-pow(Q, -1, 1 << r)) % (1 << r)
            lines.append(f"  wire [{r-1}:0] {n}_lo = {prev}[{min(r, pw)-1}:0] * {qinv};")
            lines.append(f"  wire [{max(pw, r + 12) + 1}:0] {n}_f = {prev} + {n}_lo * {Q};")
            expr = f"{n}_f[{w + r - 1}:{r}]"
        elif op == "csub":
            _, m = st
            lines.append(f"  wire [{pw}:0] {n}_d = {prev} - {m * Q};")
            expr = f"({prev} >= {m * Q}) ? {n}_d[{w-1}:0] : {prev}[{w-1}:0]"
        lines.append(f"  wire [{w-1}:0] {n} = {expr};")
        prev, pw = n, w
    lines.append(f"  assign y = {prev};")
    lines.append("endmodule")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    for k, v in KNOWN.items():
        full = complete(v["steps"])
        print(k, full, exhaustive_check(full)[:2], "scale", scale_of(full))
    rng = random.Random(0)
    for _ in range(8):
        r = random_fold_recipe(rng)
        print(r, exhaustive_check(r)[:2] if r else None)
