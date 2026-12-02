# ARGE-M2: traced vs vectorless power of a synthesized netlist (OpenROAD/OpenSTA, ORFS Docker).
# env NET=<netlist.v> VCD=<trace.vcd> SCOPE=<vcd scope of the dut>. Label: SYNTH:sky130 (no wires, ideal clock).
# With SDC+SPEF set: PNR:sky130 (wires, clock tree). Traced = zero-delay gate-level VCD of a real nonce scan (glitches not included).
set P /OpenROAD-flow-scripts/flow/platforms/sky130hd
read_lef $P/lef/sky130_fd_sc_hd.tlef
read_lef $P/lef/sky130_fd_sc_hd_merged.lef
read_liberty $P/lib/sky130_fd_sc_hd__tt_025C_1v80.lib
read_verilog $::env(NET)
# TOP: design name (default sha256d_miner; the AsicBoost PNR netlist is sha256d_miner_ab).
if {[info exists ::env(TOP)]} { link_design $::env(TOP) } else { link_design sha256d_miner }
if {[info exists ::env(SDC)]} {
  # PNR netlist (ARGE-M3): the flow's own SDC (target clock), propagated clock tree, extracted parasitics.
  read_sdc $::env(SDC)
  set_propagated_clock [all_clocks]
  read_spef $::env(SPEF)
} else {
  create_clock -name clk -period 5.0 [get_ports clk]
  set_input_delay 0 -clock clk [delete_from_list [all_inputs] [get_ports clk]]
}
read_vcd -scope $::env(SCOPE) $::env(VCD)
puts "RESULT_TRACED"
report_activity_annotation
report_power
# set_power_activity -global overrides the VCD annotation: these rows equal a pure vectorless run.
foreach a {0.1 0.25 0.5} {
  set_power_activity -global -activity $a
  puts "RESULT_VECTORLESS_GLOBAL $a"
  report_power
}
