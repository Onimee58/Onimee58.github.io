#!/usr/bin/env python3
"""Manual fallback when Google Scholar blocks the automatic fetch.
Copy the numbers from your Scholar profile (the 'All' column and the bar chart), then run, for example:

  python3 tools/set_citations.py --total 120 --h 6 --i10 4 --years 2021=4,2022=9,2023=18,2024=27,2025=41,2026=21
"""
import argparse, json, datetime
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--total", type=int, required=True)
ap.add_argument("--h", type=int, required=True)
ap.add_argument("--i10", type=int, required=True)
ap.add_argument("--years", required=True, help="comma list like 2024=27,2025=41")
a = ap.parse_args()
per = {}
for part in a.years.split(","):
    y, c = part.split("=")
    per[y.strip()] = int(c)
out = Path(__file__).resolve().parent.parent / "data" / "citations.json"
out.write_text(json.dumps({
    "updated": datetime.date.today().isoformat(),
    "total": a.total, "h_index": a.h, "i10_index": a.i10,
    "per_year": dict(sorted(per.items())),
}, indent=1) + "\n", encoding="utf-8")
print("wrote", out)
