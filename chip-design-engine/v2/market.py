"""Compare engine designs with published ML-KEM NTT hardware (workloads/ntt_mlkem/market.json).

A design `beats` a market row only if it is no worse on every axis both report
(cycles, LUT, FF, DSP) and strictly better on at least one. Missing competitor values are listed,
not assumed. Same-function is reported separately: a forward-only design that beats an
FNTT+INTT row has done less work, so that comparison is flagged `function_mismatch`.
Our LUT/FF/DSP are Yosys synthesis counts; theirs are post-P&R Vivado: every comparison carries
`tool_mismatch: true`. Rows whose design paper is not identified (only a secondary table) are shown but never
counted in `beats`. `beats` is indicative only: it ignores fmax, BRAM and axes a paper does not report.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MARKET = json.load(open(os.path.join(HERE, "workloads", "ntt_mlkem", "market.json")))
AXES = ("cycles", "lut", "ff", "dsp")


def ours(rec):
    return {"cycles": rec["cycles_sim"], "lut": rec["xc7"]["lut"], "ff": rec["xc7"]["ff"], "dsp": rec["xc7"]["dsp"]}


def compare(rec):
    o = ours(rec)
    out = []
    for row in MARKET["fpga"]:
        known = [a for a in AXES if row.get(a) is not None]
        better = [a for a in known if o[a] < row[a]]
        worse = [a for a in known if o[a] > row[a]]
        out.append({"id": row["id"], "function": row["function"], "known_axes": known,
                    "missing_axes": [a for a in AXES if a not in known],
                    "beats": not worse and bool(better), "dominated_by_it": not better and bool(worse),
                    "better_on": better, "worse_on": worse,
                    "function_mismatch": row["function"] != "FNTT",
                    "tool_mismatch": True,  # ours: Yosys synth_xilinx counts; theirs: Vivado post-P&R
                    "countable": row.get("design_paper_identified", False),
                    "cycle_atp_ratio": round(o["lut"] * o["cycles"] / (row["lut"] * row["cycles"]), 3)})
    return out


def leader():
    """The published design with the lowest LUT x cycles (any function): the bar to clear."""
    return min(MARKET["fpga"], key=lambda r: r["lut"] * r["cycles"])


def summary(rec):
    c = compare(rec)
    lead = leader()["id"]
    return {"beats": [x["id"] for x in c if x["beats"] and x["countable"]],
            "beats_same_function": [x["id"] for x in c if x["beats"] and x["countable"] and not x["function_mismatch"]],
            "indicative_only": "tool mismatch (Yosys synthesis vs Vivado P&R); fmax and BRAM not compared",
            "dominated_by": [x["id"] for x in c if x["dominated_by_it"]],
            "cycle_atp_vs_leader": next(x["cycle_atp_ratio"] for x in c if x["id"] == lead),
            "leader": lead}
