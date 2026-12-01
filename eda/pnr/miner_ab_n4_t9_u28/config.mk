# ARGE-M6 (EXP-AB1 PNR): AsicBoost Miner Core (EXP-AB1, sha256d_miner_ab) N=4 RPS=2, sky130hd.
# Same flow and floorplan settings as eda/pnr/miner_rps2_t9 (ARGE-M3, RPS=2 at 9 ns) and the same 9 ns target: the 4 lanes
# use the unchanged RPS=2 round logic (EXP-AB1 SYNTH: fmax did not drop, 125.2 vs 125.7 MHz), so equal tightness is
# expected; the achieved ratio is reported, not assumed (ADR-009 ±5 %).
export DESIGN_NAME = sha256d_miner_ab
export DESIGN_NICKNAME = sha256d_miner_ab_n4_t9_u28
export PLATFORM    = sky130hd
export VERILOG_FILES = /work/repo/sha256-virtual-asic/rtl/sha256d_miner.sv /work/repo/sha256-virtual-asic/rtl/sha256d_miner_ab.sv
export VERILOG_TOP_PARAMS = N 4 RPS 2
export SDC_FILE      = /work/repo/eda/pnr/miner_ab_n4_t9_u28/constraint.sdc
export CORE_UTILIZATION = 28
export PLACE_DENSITY = 0.43
# UTIL-1 (2026-12-01): congestion sweep point, run only to global route (make grt) to measure overflow; density = util + 0.15 as in u40/u30.
