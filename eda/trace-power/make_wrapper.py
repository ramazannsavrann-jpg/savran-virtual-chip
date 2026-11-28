"""Bus wrapper for a netlist written with `splitnets -ports` (ports like \\nonce_start[3]). Module name: miner_w."""
import re
import sys
from collections import defaultdict

net = open(sys.argv[1]).read()
decl = re.findall(r"^\s*(input|output)\s+(\\?[\w$]+(?:\[\d+\])?)\s*;", net, re.M)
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
ports = []
for b, (d, hi) in buses.items():
    ports.append(f"  {d} wire {'[' + str(hi) + ':0] ' if hi >= 0 else ''}{b}")
print("module miner_w(\n" + ",\n".join(ports) + "\n);\n  sha256d_miner u (\n" + ",\n".join(conns) + "\n  );\nendmodule")
