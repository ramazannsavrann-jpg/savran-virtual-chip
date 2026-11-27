current_design slice_pc16
create_clock -name core_clock -period 4.5 [get_ports clk]
set_input_delay 0.5 -clock core_clock [all_inputs -no_clocks]
set_output_delay 0.5 -clock core_clock [all_outputs]
