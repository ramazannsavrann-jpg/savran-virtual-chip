"""Structural mutation operators. Each returns a new genome (or None) and its operator name.
Every child is statically checked (conflict-free banks, invertible maps) before it can be evaluated."""
from __future__ import annotations

import copy
import random

import arch_ntt as A
import gf2

LANES = [1, 2, 4, 8, 16, 32]


def _repair_all(g, rng):
    for L in range(A.LAYERS):
        if A.layer_conflicts(g, L) and not A.repair_layer(g, L, rng, start=g["S"][L]):
            return False
    return True


def op_lanes(g, rng, lib):
    """Change the number of parallel butterflies (x2 or /2); schedules are rebuilt."""
    i = LANES.index(g["P"])
    choices = [j for j in (i - 1, i + 1) if 0 <= j < len(LANES)]
    c = copy.deepcopy(g)
    c["P"] = LANES[rng.choice(choices)]
    return c if _repair_all(c, rng) else None


def op_schedule(g, rng, lib):
    """Re-bind butterflies to (cycle, lane) in one layer, keeping the lane/bank structure valid."""
    c = copy.deepcopy(g)
    L = rng.randrange(A.LAYERS)
    for _ in range(50):
        c["S"][L] = gf2.elementary_mutation(g["S"][L], rng)
        if A.layer_conflicts(c, L) == 0:
            return c
    return c if A.repair_layer(c, L, rng, start=g["S"][L]) else None


def op_hazard(g, rng, lib):
    """Reorder one layer's schedule to cut the idle cycles before it (exact hazard analysis)."""
    c = copy.deepcopy(g)
    if c["gap"] == "safe":
        c["gap"] = "min"
    gp = A.gaps(c)
    if not any(gp):
        return None
    L = 1 + max(range(len(gp)), key=lambda i: gp[i])  # layer after the largest gap
    best, best_gap = c["S"][L], gp[L - 1] + (gp[L] if L < len(gp) else 0)
    for _ in range(60):
        cand = copy.deepcopy(c)
        if rng.random() < 0.5:
            cand["S"][L] = gf2.elementary_mutation(best, rng)
            if A.layer_conflicts(cand, L):
                continue
        elif not A.repair_layer(cand, L, rng, start=best, tries=20):
            continue
        g2 = A.gaps(cand)
        s = g2[L - 1] + (g2[L] if L < len(g2) else 0)
        if s < best_gap:
            best, best_gap = cand["S"][L], s
    if best == c["S"][L] and gp == A.gaps(c) and g["gap"] == "min":
        return None
    c["S"][L] = best
    return c


def op_bankmap(g, rng, lib):
    """Change the global address-to-bank map (GF(2) row/column move), then repair every layer."""
    c = copy.deepcopy(g)
    c["T"] = gf2.elementary_mutation(g["T"], rng)
    return c if _repair_all(c, rng) else None


def op_routing(g, rng, lib):
    """Rebuild one or all layers with cycle directions taken from the bank-map kernel, so the crossbar
    selection changes less from cycle to cycle (static wiring where possible)."""
    c = copy.deepcopy(g)
    before = A.routing_dynamic_bits(c)
    layers = range(A.LAYERS) if rng.random() < 0.3 else [rng.randrange(A.LAYERS)]
    for _ in range(10):
        cand = copy.deepcopy(c)
        if all(A.repair_layer(cand, L, rng, tries=20, prefer_static=True) for L in layers):
            if A.routing_dynamic_bits(cand) < before:
                return cand
    return None


def op_sparsify(g, rng, lib):
    """Greedy: accept GF(2) moves on T or one layer's schedule that keep the design valid and reduce the
    number of XOR literals in address, routing and twiddle-index logic (towards plain bit permutations)."""
    c = copy.deepcopy(g)
    best = A.address_terms(c)
    start = best
    for _ in range(60):
        cand = copy.deepcopy(c)
        if rng.random() < 0.3:
            cand["T"] = gf2.elementary_mutation(c["T"], rng)
            if not (A.t_admissible(cand) and all(A.layer_conflicts(cand, L) == 0 for L in range(A.LAYERS))):
                continue
        else:
            L = rng.randrange(A.LAYERS)
            cand["S"][L] = gf2.elementary_mutation(c["S"][L], rng)
            if A.layer_conflicts(cand, L):
                continue
        t = A.address_terms(cand)
        if t < best:
            c, best = cand, t
    return c if best < start else None


def op_reduction(g, rng, lib):
    """Swap the modular-reduction circuit for another verified one from the library."""
    names = [n for n in lib.names() if lib.steps(n) != g["red"]]
    if not names:
        return None
    c = copy.deepcopy(g)
    c["red"] = lib.steps(lib.pick(rng, exclude=g["red"]))
    return c


def op_invent_reduction(g, rng, lib):
    """Invent a new reduction circuit (random fold sequence, exhaustively proven) and use it."""
    name = lib.invent(rng)
    if name is None:
        return None
    c = copy.deepcopy(g)
    c["red"] = lib.steps(name)
    return c


def op_pipeline(g, rng, lib):
    c = copy.deepcopy(g)
    i = rng.randrange(3)
    c["pipe"][i] ^= 1
    return c


def op_style(g, rng, lib):
    """Flip one implementation style: crossbar (and-or / mux), index carrying, twiddle storage, word width."""
    c = copy.deepcopy(g)
    which = rng.choice(["xbar", "carry", "zrom", "W"])
    if which == "xbar":
        c["xbar"] = "mux" if g.get("xbar", "andor") == "andor" else "andor"
    elif which == "carry":
        c["carry"] = 1 - g.get("carry", 0)
    elif which == "zrom":
        c["zrom"] = "table" if g.get("zrom", "case") == "case" else "case"
    else:
        opts = [w for w in (1, 2, 4, 8) if w < 2 * g["P"] and w != g.get("W", 1)]
        if not opts:
            return None
        c["W"] = rng.choice(opts)
        for _ in range(200):
            if A.t_admissible(c):
                break
            c["T"] = gf2.elementary_mutation(c["T"], rng)
        return c if _repair_all(c, rng) else None
    return c


def op_gap(g, rng, lib):
    c = copy.deepcopy(g)
    c["gap"] = "safe" if g["gap"] == "min" else "min"
    return c


def op_crossover(g, rng, lib, other=None):
    """Datapath (reduction, pipeline) from one parent, memory/schedule structure from the other."""
    if other is None:
        return None
    c = copy.deepcopy(g)
    c["red"] = copy.deepcopy(other["red"])
    c["pipe"] = list(other["pipe"])
    return c


OPERATORS = {
    "lanes": op_lanes, "schedule": op_schedule, "hazard": op_hazard, "bankmap": op_bankmap,
    "routing": op_routing, "sparsify": op_sparsify, "reduction": op_reduction, "invent_reduction": op_invent_reduction,
    "pipeline": op_pipeline, "gap": op_gap, "style": op_style, "crossover": op_crossover,
}
