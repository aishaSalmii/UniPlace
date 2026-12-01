"""Print the page viewport (CSS pixels) and start time recorded in each Chrome Performance trace.
Usage (from the repository root): py evidence/performance-areeg/viewport_check.py"""
import gzip, json, sys
from pathlib import Path

folder = Path(__file__).resolve().parent
for path in sorted(folder.glob("*-run-*.json.gz")):
    data = json.load(gzip.open(path, "rt", encoding="utf-8"))
    events = data["traceEvents"] if isinstance(data, dict) else data
    meta = data.get("metadata", {}) if isinstance(data, dict) else {}
    sizes = {(e["args"]["data"]["width"], e["args"]["data"]["height"])
             for e in events if e.get("name") == "viewport" and "data" in e.get("args", {})}
    size = ", ".join(f"{w} x {h}" for w, h in sorted(sizes)) or "not recorded"
    print(f"{path.name:28} start {meta.get('startTime', '?')}  viewport {size} CSS px  DPR {meta.get('hostDPR', '?')}")