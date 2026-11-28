# ARGE-M4: RPS=4 at ~equal clock tightness (ADR-009): SYNTH fmax 60.7 MHz x PNR/SYNTH ratio of RPS=2 (0.655)
# -> ~39.8 MHz (25.1 ns) expected; 0.73 x 25.1 = 18.3 -> 18.0 ns target. Tightness checked after the run.
# Same RTL file and same flow as EXP-0010 (RPS=1); only the top parameter and the clock target change.
export DESIGN_NAME = sha256d_miner
export DESIGN_NICKNAME = sha256d_miner_rps4_t18
export PLATFORM    = sky130hd
export VERILOG_FILES = /work/repo/sha256-virtual-asic/rtl/sha256d_miner.sv
export VERILOG_TOP_PARAMS = RPS 4
export SDC_FILE      = /work/repo/eda/pnr/miner_rps4_t18/constraint.sdc
export CORE_UTILIZATION = 40
export PLACE_DENSITY = 0.55
