# RPS=2: SYNTH:sky130 fmax 121.6 MHz (8.2 ns); EXP-0010 showed PNR ~33% slower than synthesis -> expect ~12 ns.
# 10 ns target: enough pressure for the timing repair without wasting runtime on an unreachable goal.
current_design sha256d_miner
create_clock -name core_clock -period 10.0 [get_ports clk]
set_input_delay 1.0 -clock core_clock [all_inputs -no_clocks]
set_output_delay 1.0 -clock core_clock [all_outputs]
