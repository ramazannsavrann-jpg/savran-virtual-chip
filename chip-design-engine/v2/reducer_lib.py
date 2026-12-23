"""Library of verified modular-reduction circuits (known + engine-invented), persisted as JSONL.
A recipe enters only after two exhaustive checks over all 11,075,585 products: the recipe proof in
reduction.exhaustive_check and the emitted RTL in rtlcheck.reducer (Verilator). It is then synthesised alone
(sky130 area/delay, xc7 LUT/DSP) so the engine can prefer cheap circuits."""
from __future__ import annotations

import json
import os
import random
import tempfile
import time

import cost
import reduction as R
import rtlcheck

HERE = os.path.dirname(os.path.abspath(__file__))


def _unit_cost(steps):
    v = R.verilog_module("ntt_red", [tuple(s) for s in steps])
    top = "module ntt_top(input clk, input [23:0] x, output reg [11:0] y); wire [11:0] w; ntt_red r(.x(x), .y(w));" \
          " always @(posedge clk) y <= w; endmodule\n"
    src = v + top
    out = {}
    try:
        s = cost.sky130(src, 0, 1)
        out.update(red_kGE=s["logic_kGE"], red_delay_ps=s["delay_ps"])
        x = cost.xc7(src)
        out.update(red_lut=x["lut"], red_dsp=x["dsp"])
    except Exception as e:  # recorded, never hidden
        out["cost_error"] = str(e)[-300:]
    return out


class Library:
    def __init__(self, path):
        self.path = path
        self.items = {}
        if os.path.exists(path):
            for ln in open(path):
                if ln.strip():
                    try:
                        r = json.loads(ln)
                    except json.JSONDecodeError:
                        continue  # a line cut short when a run was killed mid-write
                    self.items[r["name"]] = r
        for name, k in R.KNOWN.items():
            if name not in self.items:
                self.add(name, [list(s) for s in R.complete(k["steps"])], k["origin"])
        if rtlcheck.available():  # records written before the RTL check existed (or without Verilator): check now
            for name, r in list(self.items.items()):
                if r.get("recipe_ok", r.get("ok")) and r.get("rtl_ok") is None:
                    rtl_ok, rtl_why = rtlcheck.reducer(r["steps"])
                    rec = {**r, "recipe_ok": True, "rtl_ok": rtl_ok, "rtl_proof": rtl_why, "ok": bool(rtl_ok),
                           "rtl_checked": time.strftime("%Y-%m-%dT%H:%M:%S")}
                    if rtl_ok and "red_kGE" not in rec:
                        rec.update(_unit_cost(r["steps"]))
                    self._write(rec)

    def _write(self, rec):
        with open(self.path, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        self.items[rec["name"]] = rec

    def add(self, name, steps, origin):
        recipe_ok, why, _ = R.exhaustive_check([tuple(s) for s in steps])
        rtl_ok, rtl_why = None, "not run (Verilator missing)"
        if recipe_ok and rtlcheck.available():
            rtl_ok, rtl_why = rtlcheck.reducer(steps)
        ok = bool(recipe_ok and rtl_ok)
        rec = {"name": name, "steps": steps, "origin": origin, "proof": why, "recipe_ok": recipe_ok,
               "rtl_ok": rtl_ok, "rtl_proof": rtl_why, "ok": ok, "time": time.strftime("%Y-%m-%dT%H:%M:%S")}
        if ok:
            rec.update(_unit_cost(steps))
        self._write(rec)
        return ok

    def names(self):
        return [n for n, r in self.items.items() if r.get("ok") and "red_kGE" in r]

    def steps(self, name):
        return [list(s) for s in self.items[name]["steps"]]

    def pick(self, rng, exclude=None):
        """Prefer reducers on the (kGE, delay, LUT, DSP) Pareto front, keep some exploration."""
        names = [n for n in self.names() if self.items[n]["steps"] != exclude] or self.names()
        if rng.random() < 0.3:
            return rng.choice(names)
        key = lambda n: (self.items[n]["red_kGE"], self.items[n]["red_delay_ps"] or 1e9,
                         self.items[n]["red_lut"], self.items[n]["red_dsp"])
        front = [n for n in names if not any(
            all(a <= b for a, b in zip(key(m), key(n))) and key(m) != key(n) for m in names)]
        return rng.choice(front)

    def invent(self, rng: random.Random):
        steps = R.random_fold_recipe(rng)
        if steps is None:
            return None
        steps = [list(s) for s in steps]
        if any(r["steps"] == steps for r in self.items.values()):
            return None
        name = f"fold-{len(self.items):04d}"
        return name if self.add(name, steps, "engine-invented: random fold sequence + automatic csub chain") else None
