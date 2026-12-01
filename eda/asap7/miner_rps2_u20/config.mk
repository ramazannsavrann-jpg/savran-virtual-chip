# ASAP7-3: RPS=2 rerun at util 20 / density 0.35 so RPS=1, RPS=2 and AsicBoost N=4 share identical floorplan settings.
export DESIGN_NAME = sha256d_miner
export DESIGN_NICKNAME = sha256d_miner_rps2_u20_asap7
export PLATFORM    = asap7
export VERILOG_FILES = /work/repo/sha256-virtual-asic/rtl/sha256d_miner.sv
export VERILOG_TOP_PARAMS = RPS 2
export SDC_FILE      = /work/repo/eda/asap7/miner_rps2_u20/constraint.sdc
export CORE_UTILIZATION = 20
export PLACE_DENSITY = 0.35
