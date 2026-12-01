"""VDD-1: build a Liberty (.lib) file for one sky130_fd_sc_hd corner from the SkyWater JSON sources.

The SkyWater repository (google/skywater-pdk-libs-sky130_fd_sc_hd) stores each corner as JSON: timing/<lib>__common.lib.json
(units, table templates), timing/<lib>__<corner>.lib.json (operating point) and cells/<type>/<cell>__<corner>.lib.json.
ORFS ships only tt_025C_1v80 as .lib. This converter writes our own .lib for any corner; it is validated by converting
tt_025C_1v80 and comparing STA timing/power against the ORFS tt .lib on the same netlist
(docs/benchmarks/2026-12-01-vdd1-voltage-sweep.md). Known differences: the statetable `table` attribute and
`default_fanout_load` are written in another form than the ORFS file; they only affect clock-gate cells that the
measured netlists do not use.
Usage: python3 eda/vdd/json2lib.py <skywater-libs-checkout> <corner> <out.lib>
"""
import glob
import json
import os
import sys

TABLE = {"index_1", "index_2", "index_3", "values"}


def fmt(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    return '"' + str(v).replace('"', '\\"') + '"'


def nums(xs):
    return ", ".join(repr(x) for x in xs)


def emit(key, val, out, ind):
    p = "  " * ind
    name = key.split(",", 1)
    head, arg = name[0], (name[1] if len(name) > 1 else "")
    if head == "comp_attribute":
        if isinstance(val, dict):
            for k, v in val.items():
                out.append(f"{p}{arg}({k}, {fmt(v)});")
        elif isinstance(val, list) and val and isinstance(val[0], list):
            for item in val:
                out.append(f"{p}{arg}({', '.join(fmt(x) if isinstance(x, (int, float)) else str(x) for x in item)});")
        elif isinstance(val, list):
            out.append(f"{p}{arg}({', '.join(str(x) for x in val)});")
        else:
            out.append(f"{p}{arg}({val});")
    elif head == "define" and isinstance(val, list):
        for d in val:
            out.append(f'{p}define({d["attribute_name"]}, {d["group_name"]}, {d["attribute_type"]});')
    elif head in TABLE and isinstance(val, list):
        if val and isinstance(val[0], list):
            rows = ", \\\n".join(f'{p}  "{nums(r)}"' for r in val)
            out.append(f"{p}{head}( \\\n{rows});")
        else:
            out.append(f'{p}{head}("{nums(val)}");')
    elif isinstance(val, dict):
        group(head, arg, val, out, ind)
    elif isinstance(val, list) and val and isinstance(val[0], dict):
        for g in val:
            group(head, arg, g, out, ind)
    elif isinstance(val, list):
        out.append(f'{p}{head}("{", ".join(str(x) for x in val)}");')
    else:
        out.append(f"{p}{head} : {fmt(val)};")


def group(head, arg, body, out, ind):
    p = "  " * ind
    # multi-argument groups (e.g. "ff,IQ,IQ_N" -> ff("IQ","IQ_N"), latch, statetable) keep each argument separate
    args = ", ".join(a if a.isidentifier() else f'"{a}"' for a in arg.split(",")) if arg else ""
    out.append(f"{p}{head}({args}) {{")
    simple = [(k, v) for k, v in body.items() if not isinstance(v, (dict, list)) or k.split(",")[0] in TABLE | {"comp_attribute", "define"}]
    nested = [(k, v) for k, v in body.items() if (k, v) not in simple]
    for k, v in simple + nested:
        emit(k, v, out, ind + 1)
    out.append(f"{p}}}")


def main():
    root, corner, dst = sys.argv[1:4]
    lib = f"sky130_fd_sc_hd__{corner}"
    top = json.load(open(os.path.join(root, "timing", "sky130_fd_sc_hd__common.lib.json")))
    top.update(json.load(open(os.path.join(root, "timing", f"{lib}.lib.json"))))
    files = sorted(glob.glob(os.path.join(root, "cells", "*", f"*__{corner}.lib.json")))
    out = []
    head = [(k, v) for k, v in top.items()]
    out.append(f"library({lib}) {{")
    for k, v in head:
        emit(k, v, out, 1)
    for f in files:
        cell = os.path.basename(f)[: -len(f"__{corner}.lib.json")]
        group("cell", cell, json.load(open(f)), out, 1)
    out.append("}")
    open(dst, "w").write("\n".join(out) + "\n")
    print(f"{dst}: {len(files)} cells")


if __name__ == "__main__":
    main()
