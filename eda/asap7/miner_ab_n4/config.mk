# ASAP7-3: AsicBoost Miner Core (EXP-AB1, sha256d_miner_ab) RPS=2 N=4, asap7, same settings as eda/asap7/miner_rps2.
export DESIGN_NAME = sha256d_miner_ab
export DESIGN_NICKNAME = sha256d_miner_ab_n4_asap7
export PLATFORM    = asap7
export VERILOG_FILES = /work/repo/sha256-virtual-asic/rtl/sha256d_miner.sv /work/repo/sha256-virtual-asic/rtl/sha256d_miner_ab.sv
export VERILOG_TOP_PARAMS = N 4 RPS 2
export SDC_FILE      = /work/repo/eda/asap7/miner_ab_n4/constraint.sdc
export CORE_UTILIZATION = 20
export PLACE_DENSITY = 0.35
