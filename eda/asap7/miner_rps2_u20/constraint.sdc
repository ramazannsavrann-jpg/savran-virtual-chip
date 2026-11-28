# ASAP7 time unit = ps. 2000 ps target (500 MHz), near post-CTS period of run 1.
current_design sha256d_miner
create_clock -name core_clock -period 2000 [get_ports clk]
set_input_delay 200 -clock core_clock [all_inputs -no_clocks]
set_output_delay 200 -clock core_clock [all_outputs]
