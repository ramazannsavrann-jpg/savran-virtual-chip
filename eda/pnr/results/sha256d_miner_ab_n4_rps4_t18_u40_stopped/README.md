# ARGE-M7 run 1 — stopped (failed attempt, kept as data)
Config `eda/pnr/miner_ab_n4_rps4_t18` (AsicBoost N=4 RPS=4, sky130hd, 18 ns, util 40 / density 0.55), Hetzner cpx62 178476943.
Started 2026-12-01 09:40 UTC. Global route finished 11:53. Detailed-route violations: ≈ 20.5 k (iter 7) → 16.5 k (iter 9)
→ 15.9 k (iter 14) → 15.7 k (iter 16, 21:15). That is about 100 fewer per iteration, at 30–40 min per iteration.
Stopped by the founder's decision (given ~21:20 UTC), server deleted 2026-12-01 23:13 UTC, after ≈ 13.6 h (≈ 2.8 €).
Likely cause (hypothesis; no congestion map saved): the same wiring demand as ARGE-M6 run 1 (shared hash-1 W chain, util 40). The run was still falling slowly when stopped; it was not shown to be unroutable. The iteration counts above come from progress checks; the saved tail shows iteration 18 at 31,543 mid-iteration. Only `progress_at_stop.txt` survives; this
run used the template version from before partial results were published.
Next: run 2 `eda/pnr/miner_ab_n4_rps4_t18_u30` (util 30). Lesson for the engine: check global-route overflow before
committing to detailed route (UTIL-1).
