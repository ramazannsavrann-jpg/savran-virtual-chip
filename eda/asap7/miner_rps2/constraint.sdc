# ASAP7 time unit = ps. 800 ps target (1.25 GHz).
current_design sha256d_miner
create_clock -name core_clock -period 800 [get_ports clk]
set_input_delay 80 -clock core_clock [all_inputs -no_clocks]
set_output_delay 80 -clock core_clock [all_outputs]
