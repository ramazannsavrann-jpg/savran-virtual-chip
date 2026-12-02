"""Bus wrapper for a netlist written with `splitnets -ports` (ports like \\nonce_start[3]). Module name: miner_w.
Usage: make_wrapper.py <netlist.v> [top]   (top defaults to sha256d_miner)"""
import re
import sys
from collections import defaultdict

net = open(sys.argv[1]).read()
# Bus ports (`input [31:0] x;`, as OpenROAD writes them) pass through; split bit ports (`\\x[3]`, Yosys splitnets) are regrouped.
decl = re.findall(r"^\s*(input|output)\s+(\\?[\w$]+(?:\[\d+\])?)\s*;", net, re.M)
busdecl = re.findall(r"^\s*(input|output)\s+\[(\d+):0\]\s+([\w$]+)\s*;", net, re.M)
buses: dict = defaultdict(lambda: [None, -1])
conns = []
for d, name in decl:
    m = re.match(r"\\([\w$]+)\[(\d+)\]", name)
    if m:
        b, i = m.group(1), int(m.group(2))
        buses[b][0] = d
        buses[b][1] = max(buses[b][1], i)
        conns.append(f"    .\\{b}[{i}] ({b}[{i}])")
    else:
        buses[name] = [d, -1]
        conns.append(f"    .{name}({name})")
for d, hi, name in busdecl:
    buses[name] = [d, int(hi)]
    conns.append(f"    .{name}({name})")
ports = []
for b, (d, hi) in buses.items():
    ports.append(f"  {d} wire {'[' + str(hi) + ':0] ' if hi >= 0 else ''}{b}")
print("module miner_w(\n" + ",\n".join(ports) + "\n);\n  " + (sys.argv[2] if len(sys.argv) > 2 else "sha256d_miner") + " u (\n" + ",\n".join(conns) + "\n  );\nendmodule")
