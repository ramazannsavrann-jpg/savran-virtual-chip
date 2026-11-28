# ASAP7-1: same slice RTL as EXP-0008 (eda/pnr/slice_base), ASAP7 7 nm predictive PDK (not manufacturable).
export DESIGN_NAME = slice_base
export DESIGN_NICKNAME = slice_base_asap7
export PLATFORM    = asap7
export VERILOG_FILES = /work/repo/eda/pnr/slices.sv /work/repo/sha256-virtual-asic/rtl/sha256_pipe.sv
export SDC_FILE      = /work/repo/eda/asap7/slice_base/constraint.sdc
export CORE_UTILIZATION = 40
export PLACE_DENSITY = 0.6
