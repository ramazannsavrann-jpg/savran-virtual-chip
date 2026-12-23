"""Exhaustive RTL checks (need Verilator; skipped in the light push CI, run by the engine at start and by hand:
`pytest chip-design-engine/v2/tests/test_rtl_exhaustive.py`, about 2 minutes). Each check also gets a negative
control: an RTL error at a single input value must be caught."""
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import gen_ntt  # noqa: E402
import reduction as R  # noqa: E402
import rtlcheck  # noqa: E402

pytestmark = pytest.mark.skipif(not rtlcheck.available(), reason="Verilator not installed")


def test_addsub_exhaustive_and_negative_control():
    assert rtlcheck.addsub()[0]
    broken = [ln.replace(">= 13'd", "> 13'd") for ln in gen_ntt.addsub_lines(0, "u", "t")]
    assert not rtlcheck.addsub(broken)[0]


def test_known_reducer_rtl_exhaustive_and_negative_control():
    steps = R.complete(R.KNOWN["barrett24"]["steps"])
    assert rtlcheck.reducer(steps)[0]
    good = R.verilog_module("ntt_red", [tuple(s) for s in steps])
    broken = good.replace("assign y = ", f"assign y = (x == 24'd{R.XMAX}) ? 12'd0 : ")
    assert broken != good and not rtlcheck.reducer(steps, module=broken)[0]
