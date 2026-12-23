"""Write memory/REPORT.md and memory/front.json from the design memory (no evaluation, only reading)."""
from __future__ import annotations

import json
import os
import statistics
import time

import market

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "memory")


def _red_name(g, lib):
    for n, r in lib.items.items():
        if r["steps"] == g["red"]:
            return n
    return "?"


def write(mem, lib):
    import engine
    ev = [r for r in mem if r.get("status") == "EVALUATED" and r.get("latency_ns")]
    front = sorted(engine.pareto(mem), key=lambda r: r["latency_ns"])
    by_status = {}
    for r in mem:
        by_status[r.get("status")] = by_status.get(r.get("status"), 0) + 1
    ops = {}
    for r in mem:
        o = r.get("operator")
        if o and r.get("status") not in (None,):
            d = ops.setdefault(o, [0, 0.0, 0])
            d[0] += 1
            d[1] += r.get("reward", 0.0)
            d[2] += 1 if r.get("reward", 0) >= 1.0 else 0
    errs = [abs(e) for r in ev for e in (r.get("surrogate_rel_err") or [])]
    L = []
    w = L.append
    w("# SAVRAN engine v2: ML-KEM forward-NTT search report")
    w("")
    w(f"Generated {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())} from `memory/designs/*.jsonl` "
      f"({len(mem)} records). Every design below was chosen by the engine (lanes, bank map, schedules, pipeline, "
      f"styles, reducer) inside generator templates written by Claude; no design was written by hand, and novelty "
      f"against the literature is not claimed (memory-based in-place NTTs with conflict-free bank maps are a known class). "
      f"Correctness: each EVALUATED design matched the FIPS 203 golden NTT on all 256 coefficients of 10 vectors in "
      f"Icarus simulation (a test, not a proof) and its SIM cycles equalled the static model; the reduction and "
      f"add/sub RTL is checked exhaustively with Verilator. Labels: cycles = SIM; delay/kGE = SYNTH:sky130 (Yosys+ABC, "
      f"no placement); latency ns = SIM cycles x SYNTH:sky130 delay; LUT/FF/DSP = SYNTH:xc7-yosys (not Vivado, no P&R, "
      f"fmax not measured). Coefficient storage (256x12 bit) is excluded from logic, as in BRAM-based papers; papers "
      f"without BRAM include storage in their LUTs.")
    w("")
    if ev:
        lead = market.leader()
        b = min(ev, key=lambda r: r["xc7"]["lut"] * r["cycles_sim"])
        ratio = b["xc7"]["lut"] * b["cycles_sim"] / (lead["lut"] * lead["cycles"])
        m1 = ratio <= 1 and b["xc7"]["dsp"] <= lead["dsp"]
        w(f"**Headline:** best engine design by LUT x cycles is `{b['sig'][:8]}`: {b['cycles_sim']} SIM cycles, "
          f"{b['xc7']['lut']} LUT / {b['xc7']['ff']} FF / {b['xc7']['dsp']} DSP (SYNTH:xc7-yosys) = **{ratio:.3f}x** the "
          f"market leader {lead['id']} ({lead['lut']} LUT x {lead['cycles']} cycles, {lead['dsp']} DSP, {lead['function']}, "
          f"Vivado P&R). Gate M1 (ratio <= 1 and DSP not higher): **{'reached (indicative)' if m1 else 'not reached'}**. "
          f"Not same-condition (tool, function, fmax): research class C.")
        w("")
    w("## Outcomes")
    w("")
    w("| status | count |")
    w("|---|---|")
    for k, v in sorted(by_status.items(), key=lambda x: -x[1]):
        w(f"| {k} | {v} |")
    w("")
    w("## Operators (learned by UCB1 from these outcomes)")
    w("")
    w("| operator | tries | mean reward | entered the front |")
    w("|---|---|---|---|")
    for k, (n, s, f) in sorted(ops.items(), key=lambda x: -x[1][1] / max(1, x[1][0])):
        w(f"| {k} | {n} | {s / max(1, n):.2f} | {f} |")
    w("")
    if errs:
        w(f"Surrogate (least squares on log objectives): median |relative error| {statistics.median(errs):.2f} "
          f"over {len(errs)} predictions.")
        w("")
    w("## Pareto front (latency, logic kGE, xc7 LUT)")
    w("")
    w("| sig | P | W | xbar | carry | twiddles | reduction | pipe | cycles (SIM) | delay ps (SYNTH:sky130) | latency ns (cycles x delay) | kGE | LUT | FF | DSP | LUT x cycles vs market leader |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in front[:40]:
        g = r["genome"]
        m = r.get("market") or market.summary(r)
        w(f"| {r['sig'][:8]} | {g['P']} | {g.get('W', 1)} | {g.get('xbar')} | {g.get('carry')} | {g.get('zrom')} | "
          f"{_red_name(g, lib)} | {''.join(map(str, g['pipe']))} | {r['cycles_sim']} | {r['sky130']['delay_ps']:.0f} | "
          f"{r['latency_ns']:.0f} | {r['sky130']['logic_kGE']:.1f} | {r['xc7']['lut']} | {r['xc7']['ff']} | "
          f"{r['xc7']['dsp']} | {market.summary(r)['cycle_atp_vs_leader']} |")
    w("")
    w("## Market race (published FPGA NTT designs, see workloads/ntt_mlkem/market.json)")
    w("")
    lead = market.leader()
    w(f"Market leader on LUT x cycles: **{lead['id']}** ({lead['who']}, {lead['lut']} LUT x {lead['cycles']} cycles, "
      f"{lead['dsp']} DSP, {lead['function']}).")
    w("")
    w("cycle-ATP = LUT x cycles (frequency not included: our fmax on FPGA is not measured). A ratio < 1 means fewer "
      "LUT-cycles than the competitor. Last column: engine designs no worse on every axis the paper reports (cycles, LUT, "
      "FF, DSP) and better on one. **Indicative only, not a market win:** Yosys synthesis vs Vivado P&R, fmax and BRAM "
      "not compared; rows whose design paper is not identified are not counted.")
    w("")
    w("| competitor | function | their LUT/FF/DSP/cycles | our best cycle-ATP ratio (design) | engine designs no worse on reported axes (indicative) |")
    w("|---|---|---|---|---|")
    for row in market.MARKET["fpga"]:
        best, best_r, beats = None, None, []
        for r in ev:
            c = next(x for x in market.compare(r) if x["id"] == row["id"])
            if best is None or c["cycle_atp_ratio"] < best:
                best, best_r = c["cycle_atp_ratio"], r
            if c["beats"]:
                beats.append(r["sig"][:8])
        theirs = "/".join(str(row.get(a)) for a in ("lut", "ff", "dsp", "cycles"))
        same = "" if row["function"] == "FNTT" else " (does more: not same function)"
        listed = (', '.join(beats[:5]) or 'none') if row.get("design_paper_identified") else \
            "not counted (design paper not identified)"
        w(f"| {row['id']} | {row['function']}{same} | {theirs} | "
          f"{best if best is not None else '-'} ({best_r['sig'][:8] if best_r else '-'}) | {listed} |")
    w("")
    w("## Reduction circuits in the library (recipe and emitted RTL exhaustively checked)")
    w("")
    w("| name | origin | steps | RTL check | kGE | delay ps | LUT | DSP |")
    w("|---|---|---|---|---|---|---|---|")
    for n, r in lib.items.items():
        if r.get("recipe_ok", r.get("ok")):
            rtl = {True: "pass", False: "FAIL (not used)", None: "not run yet"}[r.get("rtl_ok")]
            w(f"| {n} | {r['origin'][:40]} | {len(r['steps'])} | {rtl} | {r.get('red_kGE')} | {r.get('red_delay_ps')} | "
              f"{r.get('red_lut')} | {r.get('red_dsp')} |")
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "REPORT.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    with open(os.path.join(OUT, "front.json"), "w") as fh:
        json.dump(front, fh, indent=1)
