"""Replay a capture log through WheelFilter and show raw vs filtered steps per burst."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wheelfilter import WheelFilter

min_gap = float(sys.argv[2]) if len(sys.argv) > 2 else 0.04
settle = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
confirm = int(sys.argv[4]) if len(sys.argv) > 4 else 3
f = WheelFilter(min_gap, settle, confirm)
raw, out, prev = "", "", None
for line in open(sys.argv[1]):
    if "val=1" not in line or "VOL" not in line or "event" not in line:
        continue
    t = float(line.split()[0])
    d = 1 if "VOLUP" in line else -1
    if prev is not None and t - prev > 1.5:
        print(f"raw {raw:22} -> {out}")
        raw = out = ""
    prev = t
    raw += "U" if d > 0 else "D"
    out += "".join("U" if s > 0 else "D" for s in f.step(d, t))
print(f"raw {raw:22} -> {out}")
