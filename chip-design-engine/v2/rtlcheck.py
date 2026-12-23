"""Exhaustive RTL checks with Verilator (a few seconds each), added after the 2026-12-23 audit:
  * reducer(steps): the emitted `ntt_red` Verilog against x * scale^-1 mod q for all 11,075,585 products
    0..(q-1)^2 (the recipe itself is proven in reduction.exhaustive_check; this proves the emitted RTL);
  * addsub(): the butterfly modular add/sub expressions that gen_ntt emits, for all q^2 operand pairs.
The 10 simulation vectors per design are a test, not a proof: these checks close the arithmetic gaps that a few
vectors can miss (an error at one input value)."""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile

import reduction as R

Q = 3329


def available():
    return shutil.which("verilator") is not None


def _run(src, timeout=1800):
    with tempfile.TemporaryDirectory(prefix="rtlx_") as d:
        open(os.path.join(d, "t.v"), "w").write(src)
        c = subprocess.run(["verilator", "--binary", "-Wno-fatal", "-Wno-lint", "-Wno-WIDTH", "--top-module", "tb",
                            "t.v", "-o", "simx"], cwd=d, capture_output=True, text=True, timeout=timeout)
        if c.returncode:
            return False, "verilator build failed: " + (c.stderr or c.stdout)[-300:]
        o = subprocess.run([os.path.join(d, "obj_dir", "simx")], cwd=d, capture_output=True, text=True,
                           timeout=timeout)
    lines = [ln for ln in o.stdout.splitlines() if ln.startswith(("DONE", "BAD"))]
    done = [ln for ln in lines if ln.startswith("DONE")]
    if o.returncode or not done:
        return False, "RTL check did not finish: " + (o.stdout + o.stderr)[-300:]
    bad = int(done[-1].split("bad=")[1].split()[0])
    return bad == 0, "; ".join(lines[:4])


def reducer(steps, module=None):
    """Exhaustive check of the emitted reducer RTL. `module` overrides the Verilog (used by negative tests)."""
    steps = [tuple(s) for s in steps]
    inv = pow(R.scale_of(steps), -1, Q)
    mod = module if module is not None else R.verilog_module("ntt_red", steps)
    tb = f"""
module tb; reg [23:0] x; wire [11:0] y; ntt_red d(.x(x), .y(y)); integer bad; reg [63:0] w;
initial begin
  bad = 0;
  for (x = 0; x <= 24'd{R.XMAX}; x = x + 1) begin
    #1; w = ({{40'd0, x}} * 64'd{inv}) % 64'd{Q};
    if (y !== w[11:0]) begin bad = bad + 1; if (bad < 3) $display("BAD x=%0d y=%0d want=%0d", x, y, w); end
    if (x == 24'd{R.XMAX}) begin $display("DONE n=%0d bad=%0d", x + 1, bad); $finish; end
  end
end
endmodule
"""
    ok, why = _run(mod + tb)
    return ok, ("RTL exhaustive (Verilator, 11,075,585 inputs): " + why)


def addsub(lines=None):
    """Exhaustive check of the butterfly add/sub: e = (u + t) mod q, f = (u - t) mod q for u, t in [0, q)."""
    import gen_ntt
    body = "\n".join(lines if lines is not None else gen_ntt.addsub_lines(0, "u", "t"))
    tb = f"""
module tb; reg [11:0] u, t;
{body}
integer bad; integer n; integer a, b;
initial begin
  bad = 0; n = 0;
  for (a = 0; a < {Q}; a = a + 1) for (b = 0; b < {Q}; b = b + 1) begin
    u = a[11:0]; t = b[11:0]; #1; n = n + 1;
    if (e0_c !== (a + b) % {Q} || f0_c !== (a - b + {Q}) % {Q}) begin
      bad = bad + 1; if (bad < 3) $display("BAD u=%0d t=%0d e=%0d f=%0d", a, b, e0_c, f0_c); end
  end
  $display("DONE n=%0d bad=%0d", n, bad); $finish;
end
endmodule
"""
    ok, why = _run(tb)
    return ok, ("RTL exhaustive add/sub (Verilator, 11,082,241 pairs): " + why)
