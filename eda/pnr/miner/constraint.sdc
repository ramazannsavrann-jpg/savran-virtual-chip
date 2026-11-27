current_design sha256d_miner
create_clock -name core_clock -period 5.0 [get_ports clk]
set_input_delay 0.5 -clock core_clock [all_inputs -no_clocks]
set_output_delay 0.5 -clock core_clock [all_outputs]
