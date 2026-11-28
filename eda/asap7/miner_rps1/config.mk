# ASAP7-3: SAVRAN Miner Core at RPS=1 (same RTL as EXP-0010), asap7, same settings as eda/asap7/miner_rps2 (util 25, density 0.45).
export DESIGN_NAME = sha256d_miner
export DESIGN_NICKNAME = sha256d_miner_rps1_asap7
export PLATFORM    = asap7
export VERILOG_FILES = /work/repo/sha256-virtual-asic/rtl/sha256d_miner.sv
export VERILOG_TOP_PARAMS = RPS 1
export SDC_FILE      = /work/repo/eda/asap7/miner_rps1/constraint.sdc
export CORE_UTILIZATION = 20
export PLACE_DENSITY = 0.35
# Run 1 (util 25, density 0.45, 1100 ps): GRT-0116 congestion (overflow 11534, avg usage 11 %); post-CTS 1196 ps, 51,521 um2. Run 2: util 20, density 0.35, 1200 ps.
