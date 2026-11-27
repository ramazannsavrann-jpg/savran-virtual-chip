"""SAVRAN AI Chip Discovery Engine v0: first automatic search loop (SHA-256 workload).

Cascade per candidate: (1) FUNCTIONAL check via Verilator vs golden model, (2) SYNTH:sky130 PPA
(cached in design memory), (3) score = compressions/s per mm2. Every trial is appended to
design memory (chip-design-engine/design_memory.jsonl), including failures.
Search: Optuna TPE over architecture x parameter x core count.
Usage: python3 chip-design-engine/dse.py --trials 20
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
sys.path.insert(0, os.path.join(ROOT, "sha256-virtual-asic", "synth"))
sys.path.insert(0, os.path.join(ROOT, "sha256-virtual-asic", "tests"))

SPACE = {"core": [1, 2, 4, 8, 16], "pipe": [8, 16, 32, 64], "pipe_pc": [16, 32, 64]}


def load_memory() -> list[dict]:
    if not os.path.exists(MEM):
        return []
    return [json.loads(l) for l in open(MEM) if l.strip()]


def remember(rec: dict) -> None:
    with open(MEM, "a") as fh:
        fh.write(json.dumps(rec) + "\n")


def functional(arch: str, p: int) -> bool:
    tests = os.path.join(ROOT, "sha256-virtual-asic", "tests")
    if arch == "core":
        cmd = [sys.executable, os.path.join(tests, "run_rtl_tests.py"), "--unroll", str(p)]
    else:
        cmd = [sys.executable, os.path.join(tests, "run_pipe_tests.py"), "--design", arch, "--stages", str(p)]
    r = subprocess.run(cmd + ["--n", "50"], capture_output=True, text=True)
    return r.returncode == 0


def ppa(arch: str, p: int, cache: dict) -> dict:
    key = f"{arch}:{p}"
    if key in cache:
        return cache[key]
    import run_synth_sky130 as rs
    r = rs.synth(p, rs.ensure_lib(), 5000, arch)
    cache[key] = r
    return r


def main() -> int:
    import optuna
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=20)
    args = ap.parse_args()
    cache = {f"{m['arch']}:{m['param']}": m["ppa"] for m in load_memory() if m.get("ppa")}

    def objective(trial):
        arch = trial.suggest_categorical("arch", list(SPACE))
        p = trial.suggest_categorical(f"{arch}_param", SPACE[arch])
        cores = trial.suggest_int("cores", 1, 4)
        rec = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "arch": arch, "param": p, "cores": cores,
               "hypothesis": "throughput/area optimum between pipeline register cost and logic depth"}
        if not functional(arch, p):
            rec.update(status="FAILED_FUNCTIONAL", score=0)
            remember(rec)
            return 0.0
        r = ppa(arch, p, cache)
        # N identical cores: area and throughput both scale by N (no shared logic yet) -> same density.
        score = r["compressions_per_s_per_mm2_est"]
        rec.update(status="FUNCTIONAL", ppa=r, score=score, label="SYNTH:sky130",
                   total_area_um2=r["area_um2"] * cores,
                   total_compressions_per_s_est=r["compressions_per_s_est"] * cores)
        remember(rec)
        return score

    study = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=1))
    study.optimize(objective, n_trials=args.trials)
    print("best:", study.best_params, f"{study.best_value:,.0f} compressions/s/mm2 [SYNTH:sky130]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
