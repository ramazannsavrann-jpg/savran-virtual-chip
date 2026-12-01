# ARGE-M7: same clock target as RPS=4 (eda/pnr/miner_rps4_t18, 18.0 ns, achieved 23.97 ns in ARGE-M5).
current_design sha256d_miner_ab
create_clock -name core_clock -period 18.0 [get_ports clk]
set_input_delay 1.0 -clock core_clock [all_inputs -no_clocks]
set_output_delay 1.0 -clock core_clock [all_outputs]
