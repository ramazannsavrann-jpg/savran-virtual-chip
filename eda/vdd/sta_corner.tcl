# VDD-1: timing + power of a placed-and-routed netlist with an arbitrary Liberty corner (OpenSTA in the ORFS image).
# env LIB=<corner .lib> NET SDC SPEF [TOP] [VCD SCOPE]. Parasitics (SPEF) and clock tree are those of the tt PNR run.
set P /OpenROAD-flow-scripts/flow/platforms/sky130hd
read_lef $P/lef/sky130_fd_sc_hd.tlef
read_lef $P/lef/sky130_fd_sc_hd_merged.lef
read_liberty $::env(LIB)
read_verilog $::env(NET)
if {[info exists ::env(TOP)]} { link_design $::env(TOP) } else { link_design sha256d_miner }
read_sdc $::env(SDC)
set_propagated_clock [all_clocks]
read_spef $::env(SPEF)
puts "RESULT_WNS [sta::worst_slack -max]"
if {[catch {puts "RESULT_SLEW_CAP_VIOL [sta::max_slew_violation_count] [sta::max_capacitance_violation_count]"} e]} { puts "RESULT_SLEW_CAP_VIOL n/a" }
report_checks -path_delay max -format summary
if {[info exists ::env(VCD)]} {
  read_vcd -scope $::env(SCOPE) $::env(VCD)
  puts "RESULT_TRACED"
  report_power
}
set_power_activity -global -activity 0.1
puts "RESULT_VECTORLESS 0.1"
report_power
