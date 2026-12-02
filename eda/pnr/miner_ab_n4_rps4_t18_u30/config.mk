# ARGE-M7: AsicBoost Miner Core (sha256d_miner_ab) N=4 RPS=4, sky130hd: the best-energy RPS (ARGE-M5) combined with the
# shared hash-1 W chain (EXP-AB1). Same flow, floorplan settings and 18 ns target as eda/pnr/miner_rps4_t18 (ARGE-M5,
# achieved 23.97 ns); the achieved tightness is reported, not assumed (ADR-009 ±5 %).
# RTL: N=4 RPS=4 FUNCTIONAL (SIM): run_miner_ab_tests.py --n 4 --rps 4 -> 4,404 lane outputs, 0 mismatches.
export DESIGN_NAME = sha256d_miner_ab
export DESIGN_NICKNAME = sha256d_miner_ab_n4_rps4_t18_u30
export PLATFORM    = sky130hd
export VERILOG_FILES = /work/repo/sha256-virtual-asic/rtl/sha256d_miner.sv /work/repo/sha256-virtual-asic/rtl/sha256d_miner_ab.sv
export VERILOG_TOP_PARAMS = N 4 RPS 4
export SDC_FILE      = /work/repo/eda/pnr/miner_ab_n4_rps4_t18_u30/constraint.sdc
export CORE_UTILIZATION = 30
export PLACE_DENSITY = 0.45
# ARGE-M7 run 2 (2026-12-01): run 1 (util 40) was still at ~15.7k violations after 16 detailed-route iterations (falling slowly) when stopped (eda/pnr/results/sha256d_miner_ab_n4_rps4_t18_u40_stopped/). Util 30 / density 0.45 as ARGE-M6 run 2 (global route overflow ~0 at util 30).
