# ASAP7 time unit = ps. 2000 ps target, same as eda/asap7/miner_rps2 (same RPS=2 round stage).
current_design sha256d_miner_ab
create_clock -name core_clock -period 2000 [get_ports clk]
set_input_delay 200 -clock core_clock [all_inputs -no_clocks]
set_output_delay 200 -clock core_clock [all_outputs]
