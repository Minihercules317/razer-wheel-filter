"""Replay a capture log through WheelFilter and show raw vs filtered steps per burst.

    replay.py <capture.log> [min_gap settle confirm]

A capture is the output of `razer-wheel-filter.py -v` (lines like
`1731000000.123 raw +1 -> [1]`). The original evtest-style logs
(`... event ... VOLUP val=1`) still work.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wheelfilter import WheelFilter

min_gap = float(sys.argv[2]) if len(sys.argv) > 2 else 0.04
settle = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
confirm = int(sys.argv[4]) if len(sys.argv) > 4 else 3
f = WheelFilter(min_gap, settle, confirm)
raw, out, prev = "", "", None
def parse(line):
    parts = line.split()
    if len(parts) >= 3 and parts[1] == "raw" and parts[2] in ("+1", "-1"):
        return float(parts[0]), int(parts[2])
    if "val=1" in line and "VOL" in line and "event" in line:
        return float(parts[0]), 1 if "VOLUP" in line else -1
    return None


if len(sys.argv) < 2:
    raise SystemExit(__doc__)
for line in open(sys.argv[1]):
    step = parse(line)
    if step is None:
        continue
    t, d = step
    if prev is not None and t - prev > 1.5:
        print(f"raw {raw:22} -> {out}")
        raw = out = ""
    prev = t
    raw += "U" if d > 0 else "D"
    out += "".join("U" if s > 0 else "D" for s in f.step(d, t))
print(f"raw {raw:22} -> {out}")
