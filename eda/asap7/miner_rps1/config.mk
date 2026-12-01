# ASAP7-3: SAVRAN Miner Core at RPS=1 (same RTL as EXP-0010), asap7, first meant to match eda/asap7/miner_rps2 (util 25,
# density 0.45); final run uses util 20 / density 0.35 (see below).
export DESIGN_NAME = sha256d_miner
export DESIGN_NICKNAME = sha256d_miner_rps1_asap7
export PLATFORM    = asap7
export VERILOG_FILES = /work/repo/sha256-virtual-asic/rtl/sha256d_miner.sv
export VERILOG_TOP_PARAMS = RPS 1
export SDC_FILE      = /work/repo/eda/asap7/miner_rps1/constraint.sdc
export CORE_UTILIZATION = 20
export PLACE_DENSITY = 0.35
# Run 1 (util 25, density 0.45, 1100 ps): GRT-0116 congestion (overflow 11534, avg usage 11 %); post-CTS 1196 ps, 51,521 um2. Run 2: util 20, density 0.35, 1200 ps.
# ASAP7-3 run 3: run 2 failed again in global route (GRT-0116): all 1,858 congested gcells sit in a ~20 x 50 um strip on the
# left die edge where place_pins clustered most of the 741 I/O pins. Spread the pins and let the detailed router clear
# any small residual overflow (final DRC count is reported, not assumed).
export PLACE_PINS_ARGS = -min_distance 10 -min_distance_in_tracks
export GLOBAL_ROUTE_ARGS = -congestion_report_iter_step 5 -verbose -allow_congestion
