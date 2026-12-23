"""Independent re-check of the best engine-v2 design by LUT x cycles (read-only; writes only to /tmp).
Written by the independent auditor (2026-12-23 audit, docs/audits/2026-12-23-ENGINE-V2.md); kept in the repository
so anyone can re-check a reported result: regenerate the RTL from the stored genome, re-simulate on more vectors with
a new seed, re-synthesise for xc7 and compare with the stored record.
usage: python3 recheck_best.py [REPO] [N_RANDOM] [SEED] [SIG]"""
import hashlib, json, os, sys
repo = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
n_random = int(sys.argv[2]) if len(sys.argv) > 2 else 50
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 777001
want_sig = sys.argv[4] if len(sys.argv) > 4 else None
sys.path.insert(0, repo + "/chip-design-engine/v2")
import engine, gen_ntt, verify, cost, market, arch_ntt as A   # noqa: E402
mem = engine.load()
ev = [r for r in mem if r.get("status") == "EVALUATED"]
best = next(r for r in ev if r["sig"] == want_sig) if want_sig else min(ev, key=lambda r: r["xc7"]["lut"] * r["cycles_sim"])
g = best["genome"]
print("records", len(mem), "evaluated", len(ev), "best sig", best["sig"], "time", best["time"], "op", best["operator"])
assert A.signature(g) == best["sig"], "stored genome does not hash to its signature"
ok, why = A.valid(g); print("static valid:", ok, why)
v1, v2 = gen_ntt.generate(g)["verilog"], gen_ntt.generate(g)["verilog"]
print("generator deterministic:", v1 == v2, "verilog sha1", hashlib.sha1(v1.encode()).hexdigest()[:12])
pred = A.predicted_cycles(g)
print("pred cycles now", pred, "| stored static", best["static"]["pred_cycles"], "| stored SIM", best["cycles_sim"])
s = verify.simulate(g, n_random=n_random, seed=seed)
print("re-SIM:", {k: s.get(k) for k in ("ok", "cycles_sim", "vectors", "reason")})
x = cost.xc7(v1)
print("re-xc7:", {k: x[k] for k in ("lut", "ff", "dsp", "carry4", "lutram_cells", "bram_tiles")})
print("stored xc7:", {k: best["xc7"].get(k) for k in ("lut", "ff", "dsp", "carry4", "lutram_cells", "bram_tiles")})
same = s["ok"] and s["cycles_sim"] == best["cycles_sim"] == pred and all(x[k] == best["xc7"][k] for k in ("lut", "ff", "dsp"))
lead = market.leader()
print("LUT x cycles", x["lut"] * s.get("cycles_sim", 0), "vs leader", lead["id"], lead["lut"] * lead["cycles"],
      "ratio", round(x["lut"] * s.get("cycles_sim", 0) / (lead["lut"] * lead["cycles"]), 3), "| DSP ours/theirs", x["dsp"], lead["dsp"])
print("RECHECK", "PASS" if same else "FAIL")
