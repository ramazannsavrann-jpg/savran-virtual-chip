# ASAP7 time unit = ps. Aggressive 400 ps target (2.5 GHz) so the flow reports the true minimum period.
current_design slice_base
create_clock -name core_clock -period 400 [get_ports clk]
set_input_delay 40 -clock core_clock [all_inputs -no_clocks]
set_output_delay 40 -clock core_clock [all_outputs]
