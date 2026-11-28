# ASAP7 time unit = ps. 1200 ps target: near the run-1 post-CTS period (1196 ps).
current_design sha256d_miner
create_clock -name core_clock -period 1200 [get_ports clk]
set_input_delay 120 -clock core_clock [all_inputs -no_clocks]
set_output_delay 120 -clock core_clock [all_outputs]
