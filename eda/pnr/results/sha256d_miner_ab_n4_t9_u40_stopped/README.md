# ARGE-M6 run 1 — stopped (failed attempt, kept as data)
Config `eda/pnr/miner_ab_n4_t9` (AsicBoost N=4 RPS=2, sky130hd, 9 ns, util 40 / density 0.55), Hetzner ccx33 178475080.
Started 2026-12-01 09:25 UTC. Synthesis, floorplan, placement, CTS and global route finished (5_1_grt at 11:31).
Detailed route stalled: violations by iteration ≈ 0.9 M → … → 663,881 (iter 2) → 631,818 (iter 3) → … → 87,120 (iter 9)
→ 86,220 (iter 10, 19:07). Stopped by the founder's decision on 2026-12-01 ~19:15 UTC, after ≈ 10 h of compute
(≈ 2.2 €).
Why: the 4 lanes share the hash-1 W chain, so wiring demand is high, and at util 40 the router cannot clear congestion. At
util 20 on asap7 the same design routed cleanly (ASAP7-3).
What was lost: only `progress_at_stop.txt` (route log tail) survives. The run template served results only at the end.
Fixed since then: `cloud_pnr_http.sh` now publishes `partial.tar.gz` (reports + logs) every 2 minutes.
Next: run 2 with `eda/pnr/miner_ab_n4_t9_u30` (util 30 / density 0.45).
