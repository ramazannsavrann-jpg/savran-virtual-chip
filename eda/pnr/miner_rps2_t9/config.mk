# ARGE-M3: RPS=2 at equal clock tightness to RPS=1 (ADR-009 ±5%): RPS=1 ran at 5.0/6.79 = 74% of its fmax period;
# RPS=2 fmax period 12.16 ns (EXP-0012) -> 0.736 x 12.16 = 8.95 ns -> 9.0 ns target.
# Same RTL file and same flow as EXP-0010 (RPS=1); only the top parameter and the clock target change.
export DESIGN_NAME = sha256d_miner
export DESIGN_NICKNAME = sha256d_miner_rps2_t9
export PLATFORM    = sky130hd
export VERILOG_FILES = /work/repo/sha256-virtual-asic/rtl/sha256d_miner.sv
export VERILOG_TOP_PARAMS = RPS 2
export SDC_FILE      = /work/repo/eda/pnr/miner_rps2_t9/constraint.sdc
export CORE_UTILIZATION = 40
export PLACE_DENSITY = 0.55
