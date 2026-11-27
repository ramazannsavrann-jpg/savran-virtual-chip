set P /OpenROAD-flow-scripts/flow/platforms/sky130hd
read_lef $P/lef/sky130_fd_sc_hd.tlef
read_lef $P/lef/sky130_fd_sc_hd_merged.lef
read_liberty $P/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_verilog $::env(NET)
link_design sha256d_miner
create_clock -name clk -period 5.0 [get_ports clk]
set_input_delay 0 -clock clk [delete_from_list [all_inputs] [get_ports clk]]
puts "R2R"
report_checks -from [all_registers -clock_pins] -to [all_registers -data_pins] -format end -group_path_count 1
puts "IN2R"
report_checks -from [delete_from_list [all_inputs] [get_ports clk]] -to [all_registers -data_pins] -format end -group_path_count 1
report_wns
