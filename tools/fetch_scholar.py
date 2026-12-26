#!/usr/bin/env python3
"""Writes data/citations.json from the public Google Scholar profile.
Run locally:   pip install scholarly "bibtexparser<2" && python3 tools/fetch_scholar.py
Also run weekly by .github/workflows/scholar.yml.
If Scholar blocks the request, the existing file is left untouched."""
import json, sys, datetime
from pathlib import Path
from scholarly import scholarly

SCHOLAR_ID = "BhVJmUcAAAAJ"
OUT = Path(__file__).resolve().parent.parent / "data" / "citations.json"

try:
    a = scholarly.search_author_id(SCHOLAR_ID)
    a = scholarly.fill(a, sections=["basics", "indices", "counts"])
    per_year = {str(y): int(c) for y, c in sorted(a.get("cites_per_year", {}).items())}
    if not per_year:
        raise RuntimeError("no per-year data returned")
except Exception as e:
    print("Scholar fetch failed, keeping old data:", e)
    sys.exit(0)

OUT.write_text(json.dumps({
    "updated": datetime.date.today().isoformat(),
    "total": int(a.get("citedby", 0)),
    "h_index": int(a.get("hindex", 0)),
    "i10_index": int(a.get("i10index", 0)),
    "per_year": per_year,
}, indent=1) + "\n", encoding="utf-8")
print("updated", OUT)
