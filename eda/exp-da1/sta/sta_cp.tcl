# EXP-DA1: locate worst paths in the synthesized (unbuffered, no wires) netlist. Path LOCATION only;
# absolute delays are not fmax (no fanout repair). Usage: env NET=<netlist.v>
set P /OpenROAD-flow-scripts/flow/platforms/sky130hd
read_lef $P/lef/sky130_fd_sc_hd.tlef
read_lef $P/lef/sky130_fd_sc_hd_merged.lef
read_liberty $P/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_verilog $::env(NET)
link_design sha256d_miner
create_clock -name clk -period 5.0 [get_ports clk]
set_input_delay 0 -clock clk [delete_from_list [all_inputs] [get_ports clk]]
puts "=== worst endpoints (all)"
report_checks -path_delay max -group_path_count 15 -format end
puts "=== worst endpoints (reg->reg)"
report_checks -path_delay max -from [all_registers -clock_pins] -group_path_count 15 -format end
puts "=== worst path detail"
report_checks -path_delay max -fields {fanout}
