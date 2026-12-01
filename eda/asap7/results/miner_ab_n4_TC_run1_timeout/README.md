# AsicBoost N=4 (RPS=2) asap7 TC — run on Hetzner cpx62 178409799, stopped by its own time limit

- Flow started 2026-11-30 22:19:17 UTC; `timeout 11700` (3 h 15 min, old per-server rule) killed make at 01:34:23 UTC (exit 124).
- Detailed route had **finished**: 72 min (DRT-0501 4325 s), violations 208 → 23 → 4 → 3 → 3 → **0**, router peak 30,627 MB,
  RAM + swap peak 38,189 MB. make was killed while writing `5_2_route.odb`, so there is no final (6_*) report from this run.
- Last complete timing/power reports: `4_cts_final.rpt` (period_min 2084.75 ps) and `5_global_route.rpt` (period_min 2028.18 ps, 493.05 MHz).
  These are intermediate stages, not the final result.
- The design is rerun from scratch without a time limit (founder rule 2026-12-01); final numbers come from that run.
