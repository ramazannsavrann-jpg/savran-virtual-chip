# ARGE-M6 (EXP-AB1 PNR): AsicBoost Miner Core (EXP-AB1, sha256d_miner_ab) N=4 RPS=2, sky130hd.
# Same flow and floorplan settings as eda/pnr/miner_rps2_t9 (ARGE-M3, RPS=2 at 9 ns) and the same 9 ns target: the 4 lanes
# use the unchanged RPS=2 round logic (EXP-AB1 SYNTH: fmax did not drop, 125.2 vs 125.7 MHz), so equal tightness is
# expected; the achieved ratio is reported, not assumed (ADR-009 ±5 %).
export DESIGN_NAME = sha256d_miner_ab
export DESIGN_NICKNAME = sha256d_miner_ab_n4_t9_u30
export PLATFORM    = sky130hd
export VERILOG_FILES = /work/repo/sha256-virtual-asic/rtl/sha256d_miner.sv /work/repo/sha256-virtual-asic/rtl/sha256d_miner_ab.sv
export VERILOG_TOP_PARAMS = N 4 RPS 2
export SDC_FILE      = /work/repo/eda/pnr/miner_ab_n4_t9_u30/constraint.sdc
export CORE_UTILIZATION = 30
export PLACE_DENSITY = 0.45
# ARGE-M6 run 2 (2026-12-01): run 1 (util 40 / density 0.55) stalled in detailed route at ~86k violations after 10
# iterations (eda/pnr/results/sha256d_miner_ab_n4_t9_u40_stopped/). The 4 lanes share the hash-1 W chain, so wiring
# demand is higher than for the plain miner; util 30 / density 0.45 gives the router room. Confounder vs ARGE-M3
# (util 40): reported, not hidden.
