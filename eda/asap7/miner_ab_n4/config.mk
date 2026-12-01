# ASAP7-3: AsicBoost Miner Core (EXP-AB1, sha256d_miner_ab) RPS=2 N=4, asap7, util 20 / density 0.35 (as miner_rps1 and miner_rps2_u20).
export DESIGN_NAME = sha256d_miner_ab
export DESIGN_NICKNAME = sha256d_miner_ab_n4_asap7
export PLATFORM    = asap7
export VERILOG_FILES = /work/repo/sha256-virtual-asic/rtl/sha256d_miner.sv /work/repo/sha256-virtual-asic/rtl/sha256d_miner_ab.sv
export VERILOG_TOP_PARAMS = N 4 RPS 2
export SDC_FILE      = /work/repo/eda/asap7/miner_ab_n4/constraint.sdc
export CORE_UTILIZATION = 20
export PLACE_DENSITY = 0.35
# Pin spreading and -allow_congestion copied from miner_rps1 (its runs failed in global route where place_pins crowded
# the 741 I/O pins on one die edge); this design has 2,344 I/O pins. Final DRC count is reported, not assumed.
export PLACE_PINS_ARGS = -min_distance 10 -min_distance_in_tracks
export GLOBAL_ROUTE_ARGS = -congestion_report_iter_step 5 -verbose -allow_congestion
