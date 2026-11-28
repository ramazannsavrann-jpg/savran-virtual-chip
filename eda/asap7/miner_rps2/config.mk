# ASAP7-1: SAVRAN Miner Core at RPS=2, same RTL as EXP-0012 (eda/pnr/miner_rps2), ASAP7 7 nm predictive PDK.
export DESIGN_NAME = sha256d_miner
export DESIGN_NICKNAME = sha256d_miner_rps2_asap7
export PLATFORM    = asap7
export VERILOG_FILES = /work/repo/sha256-virtual-asic/rtl/sha256d_miner.sv
export VERILOG_TOP_PARAMS = RPS 2
export SDC_FILE      = /work/repo/eda/asap7/miner_rps2/constraint.sdc
export CORE_UTILIZATION = 25
export PLACE_DENSITY = 0.45
# Run 1 (util 40, density 0.55, 800 ps) failed in global route with congestion (GRT-0116); post-CTS 2071 ps.
# Run 2: util 25, density 0.45, 2000 ps target (near the post-CTS period, so timing repair does not inflate area).
