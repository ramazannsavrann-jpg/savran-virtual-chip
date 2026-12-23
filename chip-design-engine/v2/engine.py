"""SAVRAN engine v2: autonomous architecture search for the ML-KEM forward NTT (no language model in the loop).

    python3 engine.py --hours 2 --workers 3          # bounded run
    python3 engine.py --hours 0 --workers 3          # run until stopped (SIGTERM / Ctrl-C); resumable

Loop (all decisions by this code):
  1. choose a structural operator with UCB1 (operators that produced Pareto improvements are used more);
  2. choose parent(s) from the Pareto archive; apply the operator; static checks (conflict-free banks,
     invertible maps, exact hazard analysis); skip duplicates by genome signature;
  3. cheap filter: a least-squares surrogate learnt from the design memory predicts area/LUT/delay and skips
     children it predicts to be clearly dominated (with exploration, and its errors are recorded);
  4. cascade: RTL generation -> Icarus simulation vs the FIPS 203 golden model (FUNCTIONAL + exact cycles)
     -> Yosys xc7 (LUT/FF/DSP) -> Yosys/ABC sky130 (logic kGE, delay);
  5. every outcome, including failures and timeouts, is appended to memory/designs/<run>.jsonl (one file per run,
     so no single file outgrows git hosting limits; the engine reads all of them on start);
  6. reports (report.py) compare the front with published designs (market.py).
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import math
import os
import random
import signal
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import arch_ntt as A  # noqa: E402
import cost  # noqa: E402
import gen_ntt  # noqa: E402
import market  # noqa: E402
import operators as OPS  # noqa: E402
import reducer_lib  # noqa: E402
import rtlcheck  # noqa: E402
import verify  # noqa: E402

MEMDIR = os.path.join(HERE, "memory")
MEM = os.path.join(MEMDIR, "designs.jsonl")  # legacy single file (first local runs); still read
DESIGNS = os.path.join(MEMDIR, "designs")    # one JSONL file per run
LIB = os.path.join(MEMDIR, "reducers.jsonl")
OBJ = ("latency_ns", "logic_kGE", "xc7_lut")  # all minimised


# ---------------------------------------------------------------- evaluation (worker process)
def provenance(run_tag):
    """Code revision and tool versions, stored in every record so results from different versions stay apart."""
    import hashlib
    import subprocess

    def out(cmd):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=30, cwd=HERE)
            return (r.stdout.strip().splitlines() or ["unknown"])[0][:80]
        except Exception:
            return "unknown"
    lib = cost.rs.ensure_lib()
    return {"run": run_tag, "git": out(["git", "rev-parse", "--short", "HEAD"]),
            "yosys": out(["yosys", "-V"]), "iverilog": out(["iverilog", "-V"]),
            "verilator": out(["verilator", "--version"]),
            "sky130_lib_sha256": hashlib.sha256(open(lib, "rb").read()).hexdigest()[:16]}


def evaluate(genome, timeout_s, vector_seed=2026):
    cost.TIMEOUT = timeout_s
    t0 = time.time()
    rec = {"static": {"pred_cycles": A.predicted_cycles(genome), "gaps": A.gaps(genome),
                      "routing_dynamic_bits": A.routing_dynamic_bits(genome), "address_terms": A.address_terms(genome),
                      "lat": A.lat(genome)}}
    try:
        rec["vector_seed"] = vector_seed
        v = verify.simulate(genome, n_random=4, seed=vector_seed)
        rec["t_sim_s"] = round(time.time() - t0, 1)
        if not v["ok"]:
            rec.update(status="FAILED_FUNCTIONAL", failure_reason=v["reason"][:500])
            return rec
        rec["functional"] = (f"FUNCTIONAL (SIM, {v['vectors']} vectors vs FIPS 203 golden NTT, a test not a proof; "
                             f"reducer and add/sub RTL exhaustively checked)")
        rec["cycles_sim"] = v["cycles_sim"]
        verilog = gen_ntt.generate(genome)["verilog"]
        t1 = time.time()
        rec["xc7"] = cost.xc7(verilog)
        rec["t_xc7_s"] = round(time.time() - t1, 1)
        t1 = time.time()
        gen = gen_ntt.generate(genome)
        rec["sky130"] = cost.sky130(gen["verilog"], gen["nbanks"], gen["aw"], gen["W"])
        rec["t_sky130_s"] = round(time.time() - t1, 1)
        d = rec["sky130"]["delay_ps"]
        rec["latency_ns"] = round(rec["cycles_sim"] * d / 1000, 1) if d else None
        rec["status"] = "EVALUATED"
    except Exception as e:  # timeouts and tool errors are data too
        rec.update(status="EVAL_ERROR", failure_reason=(type(e).__name__ + ": " + str(e))[-500:],
                   trace=traceback.format_exc()[-800:])
    rec["t_total_s"] = round(time.time() - t0, 1)
    return rec


# ---------------------------------------------------------------- archive, surrogate, bandit
def objectives(r):
    return (r["latency_ns"], r["sky130"]["logic_kGE"], r["xc7"]["lut"])


def dominates(a, b):
    return all(x <= y for x, y in zip(a, b)) and a != b


def pareto(recs):
    ok = [r for r in recs if r.get("status") == "EVALUATED" and r.get("latency_ns")]
    return [r for r in ok if not any(dominates(objectives(o), objectives(r)) for o in ok)]


def features(g, lib):
    red = lib.items.get(g.get("red_name", ""), {})
    if not red:
        red = next((x for x in lib.items.values() if x["steps"] == g["red"]), {})
    p = A.p_of(g)
    return [1.0, g["P"], p, *g["pipe"], A.routing_dynamic_bits(g) / max(1, 2 * g["P"]), A.address_terms(g) / 100,
            g.get("W", 1), g.get("carry", 0), 1.0 if g.get("xbar") == "mux" else 0.0,
            1.0 if g.get("zrom") == "table" else 0.0,
            g["P"] * red.get("red_kGE", 1.0), g["P"] * red.get("red_lut", 100), g["P"] * red.get("red_dsp", 1),
            math.log(A.predicted_cycles(g)), red.get("red_delay_ps", 3000) / 1000]


class Surrogate:
    def __init__(self):
        self.w = None

    def fit(self, rows, lib):
        import numpy as np
        rows = [r for r in rows if r.get("status") == "EVALUATED" and r.get("latency_ns")]
        if len(rows) < 12:
            self.w = None
            return
        X = np.array([features(r["genome"], lib) for r in rows])
        Y = np.log(np.array([objectives(r) for r in rows]))
        self.w, *_ = np.linalg.lstsq(X, Y, rcond=None)

    def predict(self, g, lib):
        import numpy as np
        if self.w is None:
            return None
        return [float(x) for x in np.exp(np.array(features(g, lib)) @ self.w)]


class Bandit:
    def __init__(self, names):
        self.n = {k: 0 for k in names}
        self.r = {k: 0.0 for k in names}

    def pick(self, rng):
        total = sum(self.n.values()) + 1
        untried = [k for k, v in self.n.items() if v == 0]
        if untried:
            return rng.choice(untried)
        return max(self.n, key=lambda k: self.r[k] / self.n[k] + 0.6 * math.sqrt(2 * math.log(total) / self.n[k]))

    def update(self, k, reward):
        self.n[k] += 1
        self.r[k] += reward


# ---------------------------------------------------------------- main loop
def memory_files():
    files = [MEM] if os.path.exists(MEM) else []
    if os.path.isdir(DESIGNS):
        files += sorted(os.path.join(DESIGNS, f) for f in os.listdir(DESIGNS) if f.endswith(".jsonl"))
    return files


def load(path=None):
    """All design records: one file if `path` is given, else every memory file."""
    if path is None:
        return [r for f in memory_files() for r in load(f)]
    if not os.path.exists(path):
        return []
    out = []
    for l in open(path):
        if l.strip():
            try:
                out.append(json.loads(l))
            except json.JSONDecodeError:
                pass  # a line cut short when a run was killed mid-write
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=1.0, help="0 = run until stopped")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--max-evals", type=int, default=0)
    ap.add_argument("--seed", type=int, default=int(time.time()))
    ap.add_argument("--timeout", type=int, default=1500, help="seconds per Yosys call")
    ap.add_argument("--max-lanes", type=int, default=16)
    ap.add_argument("--report-every", type=int, default=10)
    ap.add_argument("--run-tag", default=time.strftime("%Y%m%d-%H%M%S", time.gmtime()),
                    help="name of this run's memory file under memory/designs/")
    a = ap.parse_args()
    os.makedirs(DESIGNS, exist_ok=True)
    run_file = os.path.join(DESIGNS, f"run-{a.run_tag}.jsonl")
    for path in memory_files() + [LIB]:  # a killed run can leave a half-written last line: end it so new records stay whole
        if os.path.exists(path) and os.path.getsize(path):
            with open(path, "rb+") as fh:
                fh.seek(-1, os.SEEK_END)
                if fh.read(1) != b"\n":
                    fh.write(b"\n")
    rng = random.Random(a.seed)
    if not rtlcheck.available():
        sys.exit("engine: Verilator is required for the exhaustive RTL checks (apt-get install verilator)")
    ok, why = rtlcheck.addsub()
    print(json.dumps({"addsub_check": why}), flush=True)
    if not ok:
        sys.exit("engine: butterfly add/sub RTL failed its exhaustive check: " + why)
    lib = reducer_lib.Library(LIB)
    prov = provenance(a.run_tag)
    mem = load()
    seen = {r["sig"] for r in mem}
    bandit = Bandit(list(OPS.OPERATORS))
    for r in mem:  # resume: rebuild operator statistics from the memory
        if r.get("operator") in bandit.n:
            bandit.update(r["operator"], r.get("reward", 0.0))
    sur = Surrogate()
    sur.fit(mem, lib)
    stop = {"flag": False}
    signal.signal(signal.SIGTERM, lambda *_: stop.update(flag=True))
    deadline = time.time() + a.hours * 3600 if a.hours > 0 else float("inf")
    lanes = [x for x in OPS.LANES if x <= a.max_lanes]
    OPS.LANES[:] = lanes
    evals = 0

    def write(rec):
        with open(run_file, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        mem.append(rec)

    def propose():
        """Return (genome, meta) or (None, meta) for a rejected proposal."""
        front = pareto(mem)
        functional = [r for r in mem if r.get("status") == "EVALUATED"]
        if len(functional) < 2 * a.workers or rng.random() < 0.05:  # bootstrap / random immigrant
            g = A.random_genome(rng, P=rng.choice([x for x in lanes if x <= 8]), red=lib.steps(lib.pick(rng)))
            g["W"] = g.get("W", 1)
            return g, {"operator": "random", "parents": []}
        op = bandit.pick(rng)
        pool = front if (front and rng.random() < 0.8) else functional
        p1 = rng.choice(pool)
        other = rng.choice(front or functional)["genome"] if op == "crossover" else None
        fn = OPS.OPERATORS[op]
        child = fn(p1["genome"], rng, lib, other) if op == "crossover" else fn(p1["genome"], rng, lib)
        meta = {"operator": op, "parents": [p1["sig"]] + ([A.signature(other)] if other else [])}
        if child is not None and child["P"] not in lanes:
            child = None
        return child, meta

    with cf.ProcessPoolExecutor(max_workers=a.workers) as ex:
        running = {}
        while not stop["flag"]:
            while len(running) < a.workers and time.time() < deadline and not stop["flag"] and \
                    (not a.max_evals or evals + len(running) < a.max_evals):
                try:
                    g, meta = propose()
                except Exception as e:
                    g, meta = None, {"operator": "error", "parents": [], "error": str(e)[-200:]}
                base = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "origin": "engine", "prov": prov, **meta}
                if g is None:
                    if meta["operator"] in bandit.n:
                        bandit.update(meta["operator"], 0.0)
                    continue
                ok, why = A.valid(g)
                sig = A.signature(g)
                if not ok:
                    write({**base, "sig": sig, "status": "REJECTED_STATIC", "failure_reason": why, "genome": g,
                           "reward": 0.0})
                    bandit.update(meta["operator"], 0.0) if meta["operator"] in bandit.n else None
                    continue
                if sig in seen:
                    if meta["operator"] in bandit.n:
                        bandit.update(meta["operator"], 0.0)
                    continue
                seen.add(sig)
                pred = sur.predict(g, lib)
                front_obj = [objectives(r) for r in pareto(mem)]
                if pred and front_obj and rng.random() > 0.25 and \
                        any(all(f <= 0.85 * p for f, p in zip(fo, pred)) for fo in front_obj):
                    write({**base, "sig": sig, "status": "FILTERED_SURROGATE", "genome": g,
                           "surrogate_pred": pred, "reward": 0.0})
                    bandit.update(meta["operator"], 0.0) if meta["operator"] in bandit.n else None
                    continue
                fut = ex.submit(evaluate, g, a.timeout, rng.randrange(1, 2**31))
                running[fut] = (g, sig, base, pred)
            if not running:
                break
            done, _ = cf.wait(list(running), timeout=30, return_when=cf.FIRST_COMPLETED)
            for fut in done:
                g, sig, base, pred = running.pop(fut)
                try:
                    res = fut.result()
                except Exception as e:
                    res = {"status": "EVAL_ERROR", "failure_reason": str(e)[-300:]}
                rec = {**base, "sig": sig, "genome": g, **res, "surrogate_pred": pred}
                reward = 0.0
                if rec["status"] == "EVALUATED" and rec.get("latency_ns"):
                    rec["market"] = market.summary(rec)
                    front = pareto(mem)
                    if not any(dominates(objectives(f), objectives(rec)) for f in front):
                        reward = 1.0
                    else:
                        parents = [m for m in mem if m["sig"] in base["parents"] and m.get("latency_ns")]
                        if parents and any(x < y for p in parents for x, y in zip(objectives(rec), objectives(p))):
                            reward = 0.3
                    if pred:
                        rec["surrogate_rel_err"] = [round(p / o - 1, 3) for p, o in zip(pred, objectives(rec))]
                rec["reward"] = reward
                write(rec)
                evals += 1
                if base["operator"] in bandit.n:
                    bandit.update(base["operator"], reward)
                print(json.dumps({k: rec.get(k) for k in ("time", "operator", "status", "cycles_sim", "latency_ns",
                                                          "reward", "failure_reason")}
                                 | {"P": g["P"], "lut": rec.get("xc7", {}).get("lut"),
                                    "kGE": rec.get("sky130", {}).get("logic_kGE")}), flush=True)
                if evals % 5 == 0:
                    sur.fit(mem, lib)
                if evals % a.report_every == 0:
                    import report
                    report.write(mem, lib)
            if (time.time() >= deadline or (a.max_evals and evals >= a.max_evals)) and not running:
                break
        import report
        report.write(mem, lib)
    return 0


if __name__ == "__main__":
    sys.exit(main())
