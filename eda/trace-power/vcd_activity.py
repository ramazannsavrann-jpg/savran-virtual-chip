"""Mean switching activity (transitions per 5 ns clock period) of all 1-bit signals in a VCD, excluding the clock.
Same unit as OpenSTA set_power_activity. Usage: python3 vcd_activity.py trace.vcd [period_ps=5000]"""
import sys

path = sys.argv[1]
period = float(sys.argv[2]) if len(sys.argv) > 2 else 5000.0
ids, clk_ids, last, toggles = {}, set(), {}, {}
t0 = t1 = None
scale_ps = 1.0
with open(path) as fh:
    for line in fh:
        if line.startswith("$timescale"):
            nxt = line if "s" in line.split("$timescale")[1] else next(fh)
            tok = nxt.replace("$timescale", "").replace("$end", "").strip()
            num = "".join(c for c in tok if c.isdigit()) or "1"
            unit = tok[len(num):].strip()
            scale_ps = float(num) * {"s": 1e12, "ms": 1e9, "us": 1e6, "ns": 1e3, "ps": 1.0, "fs": 1e-3}[unit]
        elif line.startswith("$var"):
            p = line.split()
            if p[2] == "1":
                ids[p[3]] = p[4]
                if p[4] == "clk":
                    clk_ids.add(p[3])
        elif line.startswith("#"):
            t = int(line[1:])
            t0 = t if t0 is None else t0
            t1 = t
        elif line and line[0] in "01xzXZ" and len(line) > 1:
            v, i = line[0], line[1:].strip()
            if i in ids:
                if i in last and last[i] != v:
                    toggles[i] = toggles.get(i, 0) + 1
                last[i] = v
cycles = (t1 - t0) * scale_ps / period
nets = [i for i in ids if i not in clk_ids]
acts = sorted(toggles.get(i, 0) / cycles for i in nets)
n = len(acts)
print(f"signals={n} cycles={cycles:.0f} mean_activity={sum(acts) / n:.3f} median={acts[n // 2]:.3f} "
      f"share_zero={sum(1 for a in acts if a == 0) / n:.3f} share_ge_0.4={sum(1 for a in acts if a >= 0.4) / n:.3f}")
