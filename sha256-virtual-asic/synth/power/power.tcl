# Vectorless power estimate (SYNTH:sky130, tt_025C_1v80, no wires).
# ACT = default switching activity per input/register output (fraction of clock).
read_liberty $::env(LIB)
read_verilog $::env(NET)
link_design sha256d_miner
create_clock -name clk -period $::env(PERIOD) [get_ports clk]
set_input_delay 0 -clock clk [delete_from_list [all_inputs] [get_ports clk]]
set_power_activity -global -activity $::env(ACT)
report_power
