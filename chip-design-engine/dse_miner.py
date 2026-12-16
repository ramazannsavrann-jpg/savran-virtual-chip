"""DSE-1: design-space exploration over the Miner Core family with two objectives (ADR-009):
energy per hash (traced SYNTH:sky130, ARGE-M2 method) and hashes/s per mm2 (SYNTH:sky130, ABC fmax estimate).

Space: family {miner (N=1), ab (AsicBoost, N lanes)} x RPS {1,2,3,4,6,8} x N {2,4} for ab.
Cascade per point (cheap first): (1) FUNCTIONAL in RTL simulation vs the golden model; (2) SYNTH area + ABC delay;
(3) traced energy (eval_traced.sh: gate-level nonce scan must match the golden model, then OpenSTA with the VCD).
Every evaluated point is appended to chip-design-engine/design_memory.jsonl (including failures) and the Pareto front
(min energy, max density) is printed. The space is small (18 points), so it is enumerated; a sampler (e.g. Optuna
NSGA-II) is only worth adding once continuous knobs (clock target, utilisation) enter the space.
Usage: python3 chip-design-engine/dse_miner.py [--points miner:4:1,ab:4:4] [--no-traced]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MEM = os.path.join(HERE, "design_memory.jsonl")
TESTS = os.path.join(ROOT, "sha256-virtual-asic", "tests")
sys.path.insert(0, os.path.join(ROOT, "sha256-virtual-asic", "synth"))
RPS = [1, 2, 3, 4, 6, 8]
PERIOD_NS = 5.0  # ARGE-M2 Report A clock for traced SYNTH power


def space():
    pts = [("miner", r, 1) for r in RPS]
    pts += [("ab", r, n) for r in RPS for n in (2, 4)]
    return pts


def functional(fam, r, n):
    if fam == "miner":
        cmd = [sys.executable, os.path.join(TESTS, "run_miner_tests.py"), "--rps", str(r)]
    else:
        cmd = [sys.executable, os.path.join(TESTS, "run_miner_ab_tests.py"), "--n", str(n), "--rps", str(r)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr)[-600:]


def synth(fam, r, n):
    import run_synth_sky130 as rs
    lib = rs.ensure_lib()
    if fam == "miner":
        return rs.synth(r, lib, 5000, "miner")
    return rs.synth(n, lib, 5000, "miner_ab", {"RPS": r})


def traced(fam, r, n):
    out = subprocess.run(["bash", os.path.join(HERE, "eval_traced.sh"), fam, str(r), str(n)],
                         capture_output=True, text=True, cwd=ROOT).stdout
    gate_ok = "GATE_OK 1" in out
    p = [l.split()[1] for l in out.splitlines() if l.startswith("TRACED_POWER_W")]
    p = float(p[0]) if p and p[0] != "none" else None
    return gate_ok, p


def pareto(rows):
    front = []
    for a in rows:
        if any(b is not a and b["energy_nj"] <= a["energy_nj"] and b["density_mhps_mm2"] >= a["density_mhps_mm2"]
               and (b["energy_nj"] < a["energy_nj"] or b["density_mhps_mm2"] > a["density_mhps_mm2"]) for b in rows):
            continue
        front.append(a)
    return sorted(front, key=lambda x: x["energy_nj"])


def evaluate(fam, r, n, do_traced, cache):
    key = f"{fam}:{r}:{n}"
    if key in cache:
        return cache[key]
    rec = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "id": f"DSE-1:{key}", "parent_id": "DSE-1",
           "arch": "sha256d_miner" if fam == "miner" else "sha256d_miner_ab", "params": {"RPS": r, "N": n},
           "mutation_type": "parameter (RPS x AsicBoost N)", "hypothesis": "energy/density Pareto over RPS and lane sharing"}
    ok, tail = functional(fam, r, n)
    if not ok:
        # Keep the tool output: a failed test can be a design bug or a broken environment (e.g. no C++ compiler for
        # Verilator); the two must not be confused in the design memory.
        rec.update(functional_status="FAILED_FUNCTIONAL", failure_reason="RTL simulation vs golden model failed",
                   failure_output_tail=tail)
        return rec
    rec["functional_status"] = "FUNCTIONAL (SIM)"
    s = synth(fam, r, n)
    hps = s.get("hashes_per_s_est") or 0
    rec.update(sky130_area_um2=s["area_um2"], ff_count=s["ff_cells"], logic_delay_ps=s["logic_delay_ps"],
               density_mhps_mm2=(hps / 1e6) / (s["area_um2"] / 1e6) if hps else None, label="SYNTH:sky130 (ABC -D 5000)")
    if do_traced:
        ok, p = traced(fam, r, n)
        rec.update(gate_level="FUNCTIONAL (gate, golden model)" if ok else "FAILED_GATE",
                   traced_power_w_at_5ns=p, energy_nj=(p * PERIOD_NS / n) if (ok and p) else None,
                   energy_label="SYNTH:sky130 traced (zero-delay VCD, 5 ns, Report A)")
        if not ok:
            rec["failure_reason"] = "gate-level scan mismatch or no traced power"
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--points", default="", help="comma list fam:RPS:N (default: whole space)")
    ap.add_argument("--no-traced", action="store_true")
    a = ap.parse_args()
    pts = [tuple(int(x) if i else x for i, x in enumerate(p.split(":"))) for p in a.points.split(",") if p] or space()
    cache = {}
    rows = []
    for fam, r, n in pts:
        rec = evaluate(fam, r, n, not a.no_traced, cache)
        with open(MEM, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(json.dumps({k: rec.get(k) for k in ("id", "functional_status", "sky130_area_um2", "density_mhps_mm2",
                                                  "energy_nj", "failure_reason")}), flush=True)
        if rec.get("energy_nj") and rec.get("density_mhps_mm2"):
            rows.append(rec)
    if rows:
        print("PARETO (min energy, max density) [SYNTH:sky130]:")
        for p in pareto(rows):
            print(f"  {p['id']}: {p['energy_nj']:.3f} nJ/hash, {p['density_mhps_mm2']:.1f} MH/s/mm2")
    return 0


if __name__ == "__main__":
    sys.exit(main())
