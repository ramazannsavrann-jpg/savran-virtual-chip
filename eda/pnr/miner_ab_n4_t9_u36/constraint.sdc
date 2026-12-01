# ARGE-M6: same clock target as RPS=2 (eda/pnr/miner_rps2_t9, 9.0 ns, achieved 12.55 ns in ARGE-M3).
current_design sha256d_miner_ab
create_clock -name core_clock -period 9.0 [get_ports clk]
set_input_delay 1.0 -clock core_clock [all_inputs -no_clocks]
set_output_delay 1.0 -clock core_clock [all_outputs]
