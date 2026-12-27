#!/usr/bin/env python3
"""Interactive citation updater (manual fallback when Google Scholar blocks automatic fetching).

Run from the site folder:   python3 tools/update_citations.py
It shows the current numbers, lets you pick what to change, and saves data/citations.json.
Then publish with:  git add -A && git commit -m "Update citations" && git push
"""
import json, datetime
from pathlib import Path

F = Path(__file__).resolve().parent.parent / "data" / "citations.json"
d = json.loads(F.read_text(encoding="utf-8"))
d.setdefault("per_year", {})
this_year = str(datetime.date.today().year)
changed = False


def ask_int(prompt, current):
    while True:
        s = input(f"{prompt} [{current}]: ").strip()
        if not s:
            return current
        if s.isdigit():
            return int(s)
        print("  Please type a whole number, or press Enter to keep it.")


def show():
    print("\nCurrent values (last updated %s)" % d.get("updated", "?"))
    print("  Total citations :", d["total"])
    print("  h-index         :", d["h_index"])
    print("  i10-index       :", d["i10_index"])
    print("  Per year        :", ", ".join(f"{y}={c}" for y, c in sorted(d["per_year"].items())))


while True:
    show()
    print("\nWhat do you want to update?")
    print("  1  Total citations")
    print("  2  h-index")
    print("  3  i10-index")
    print(f"  4  Citations for {this_year} (this year)")
    print(f"  5  Citations for {int(this_year) + 1} (next year, add or change)")
    print("  6  Citations for another year")
    print("  7  All of the above, one after another")
    print("  0  Save and quit   (q = quit without saving)")
    c = input("Choose: ").strip().lower()
    if c == "q":
        print("Quit without saving.")
        raise SystemExit
    if c == "0":
        break
    if c in ("1", "7"):
        d["total"] = ask_int("Total citations", d["total"]); changed = True
    if c in ("2", "7"):
        d["h_index"] = ask_int("h-index", d["h_index"]); changed = True
    if c in ("3", "7"):
        d["i10_index"] = ask_int("i10-index", d["i10_index"]); changed = True
    if c in ("4", "7"):
        d["per_year"][this_year] = ask_int(f"Citations in {this_year}", d["per_year"].get(this_year, 0)); changed = True
    if c == "5":
        y = str(int(this_year) + 1)
        d["per_year"][y] = ask_int(f"Citations in {y}", d["per_year"].get(y, 0)); changed = True
    if c == "6":
        y = input("Year (for example 2024): ").strip()
        if y.isdigit() and len(y) == 4:
            d["per_year"][y] = ask_int(f"Citations in {y}", d["per_year"].get(y, 0)); changed = True
        else:
            print("  That is not a valid year.")
    if c not in ("1", "2", "3", "4", "5", "6", "7"):
        print("  Please choose a number from the menu.")

if changed:
    d["per_year"] = dict(sorted(d["per_year"].items()))
    d["updated"] = datetime.date.today().isoformat()
    F.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8")
    print("\nSaved.")
    show()
    print('\nNow run:  git add -A && git commit -m "Update citations" && git push')
else:
    print("Nothing changed.")
