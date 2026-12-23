"""Light tests for engine v2 (run in CI on push; no EDA tools needed)."""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "workloads", "ntt_mlkem"))

import arch_ntt as A  # noqa: E402
import gen_ntt  # noqa: E402
import gf2  # noqa: E402
import golden  # noqa: E402
import reduction as R  # noqa: E402


def test_golden_zetas_fips203_appendix_a():
    assert golden.ZETAS[:8] == [1, 1729, 2580, 3289, 2642, 630, 1897, 848]


def test_golden_ntt_multiplication_matches_schoolbook():
    r = random.Random(1)
    f = [r.randrange(golden.Q) for _ in range(256)]
    g = [r.randrange(golden.Q) for _ in range(256)]
    assert golden.intt(golden.ntt(f)) == f
    assert golden.intt(golden.multiply_ntts(golden.ntt(f), golden.ntt(g))) == golden.negacyclic_mul(f, g)


def test_known_reductions_exhaustive():
    for k in R.KNOWN.values():
        ok, why, _ = R.exhaustive_check(R.complete(k["steps"]))
        assert ok, why


def test_broken_reduction_is_rejected():
    ok, why, _ = R.exhaustive_check([("barrett", 24, 5039)])  # missing final subtraction
    assert not ok


def test_gf2_inverse():
    rng = random.Random(3)
    for _ in range(20):
        m = gf2.random_invertible(8, rng)
        inv = A._inverse(m)
        for x in range(256):
            assert gf2.apply(inv, gf2.apply(m, x)) == x


def test_random_genomes_are_conflict_free_and_generate():
    rng = random.Random(5)
    red = [list(s) for s in R.complete(R.KNOWN["mont16"]["steps"])]
    for P, W in [(1, 1), (2, 2), (4, 2), (8, 4), (16, 8)]:
        g = A.random_genome(rng, P=P, red=red, W=W)
        assert A.valid(g)[0]
        out = gen_ntt.generate(g)
        assert "module ntt_top" in out["verilog"]
        assert out["pred_cycles"] == 7 * (128 // P) + sum(A.gaps(g)) + A.lat(g)


def test_bank_conflict_is_detected():
    rng = random.Random(7)
    g = A.random_genome(rng, P=4, red=[], W=1)
    g["S"][3] = gf2.identity(7)
    g["T"] = gf2.identity(8)  # bank = low address bits: layer len=2..4 partners collide
    assert not A.valid(g)[0]
