# Usage (OpenROAD in ORFS Docker): env NET=<netlist.v>. Vectorless power for activities
# 0.1 / 0.25 / 0.5 at a 5 ns clock. Label: SYNTH:sky130 (no wires, ideal clock).
set P /OpenROAD-flow-scripts/flow/platforms/sky130hd
read_lef $P/lef/sky130_fd_sc_hd.tlef
read_lef $P/lef/sky130_fd_sc_hd_merged.lef
read_liberty $P/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_verilog $::env(NET)
link_design sha256d_miner
# Energy per cycle = P * period is (almost) period-independent (dynamic power ~ f, leakage ~0),
# so power is reported at a fixed 5 ns clock; fmax comes from the ABC timing in run_synth_sky130.py.
create_clock -name clk -period 5.0 [get_ports clk]
set_input_delay 0 -clock clk [delete_from_list [all_inputs] [get_ports clk]]
foreach a {0.1 0.25 0.5} {
  set_power_activity -global -activity $a
  puts "RESULT_ACT $a"
  report_power
}
