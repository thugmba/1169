#!/usr/bin/env python3
"""Build the Session 5.2 starter folder zip and print the answer keys.

Usage: python3 scripts/build_skills_lab_5_2.py
Source: data/session_5_2_skills_lab/
Output: data/session_5_2_skills_lab.zip (top folder: Skills_Lab/)

The zip adds two empty folders that git cannot track:
  Skills_Lab/.agents/skills/  (installed skills go here)
  Skills_Lab/output/          (the agent saves reports here)

The script also checks the expense answer key against the policy rules,
so the key on the lecture page matches the CSV in the zip.
"""

from __future__ import annotations

import csv
import subprocess
import sys
import tempfile
import zipfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "session_5_2_skills_lab"
OUT = ROOT / "data" / "session_5_2_skills_lab.zip"
TOP = "Skills_Lab"
EMPTY_DIRS = [".agents/", ".agents/skills/", "output/"]

# The answer key written on the lecture page (claim -> rule numbers).
EXPECTED_PROBLEMS = {
    "E03": [3], "E05": [4], "E08": [2], "E09": [6], "E11": [5],
    "E13": [3, 5, 6], "E14": [1], "E16": [5], "E20": [1, 3], "E24": [2],
}
EXPECTED_CANNOT = {"E07", "E17"}


def check_claims(staff_meal_limit: int = 250):
    problems, cannot = {}, set()
    with (SRC / "inputs" / "expense_claims_november.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cid, amount, note = r["claim_id"], int(r["amount_ntd"]), r["note"].lower()
            rules = []
            if amount > 200 and r["receipt"] != "Yes":
                rules.append(1)
            if (date.fromisoformat(r["submit_date"]) - date.fromisoformat(r["expense_date"])).days > 30:
                rules.append(2)
            if r["category"] in ("Staff meal", "Client meal"):
                if not r["people"]:
                    cannot.add(cid)
                else:
                    limit = staff_meal_limit if r["category"] == "Staff meal" else 600
                    if amount / int(r["people"]) > limit:
                        rules.append(3)
            if r["category"] == "Taxi":
                if not note:
                    cannot.add(cid)
                elif not ("after closing" in note or "carrying" in note):
                    rules.append(4)
            if any(w in note for w in ("wine", "beer", "parking ticket", "fine", "phone case")):
                rules.append(5)
            if amount >= 3000 and r["manager_approval"] != "Yes":
                rules.append(6)
            if rules:
                problems[cid] = (r["employee"], amount, sorted(set(rules)))
    return problems, cannot


def build_zip() -> None:
    files = sorted(p for p in SRC.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo(f"{TOP}/"), "")
        for d in EMPTY_DIRS:
            z.writestr(zipfile.ZipInfo(f"{TOP}/{d}"), "")
        for p in files:
            z.write(p, f"{TOP}/{p.relative_to(SRC).as_posix()}")
    print(f"Wrote {OUT.relative_to(ROOT)} ({len(files)} files)")


def main() -> None:
    problems, cannot = check_claims()
    got = {k: v[2] for k, v in problems.items()}
    if got != EXPECTED_PROBLEMS or cannot != EXPECTED_CANNOT:
        sys.exit(f"Answer key mismatch:\n  computed {got}, cannot {cannot}")
    total = sum(v[1] for v in problems.values())
    print("Expense key OK:", len(problems), "problem claims, NT$", f"{total:,}", "| cannot decide:", sorted(cannot))
    for cid, (emp, amt, rules) in sorted(problems.items()):
        print(f"  {cid} {emp} NT${amt:,} rules {rules}")

    p400, _ = check_claims(staff_meal_limit=400)
    total400 = sum(v[1] for v in p400.values())
    print("After policy change (staff meal NT$400):", len(p400), "problem claims, NT$", f"{total400:,}")
    print("  dropped:", sorted(set(problems) - set(p400)), "| E20 rules now:", p400["E20"][2])

    script = SRC / "skill_library" / "sales-brief" / "scripts" / "make_brief.py"
    with tempfile.TemporaryDirectory() as tmp:
        for month in ("october", "november"):
            out = subprocess.run(
                [sys.executable, str(script), str(SRC / "inputs" / f"sales_{month}.csv"), f"{tmp}/{month}.html"],
                check=True, capture_output=True, text=True,
            ).stdout
            print(f"Sales {month}:", " | ".join(l.strip() for l in out.splitlines()[2:6]))

    build_zip()


if __name__ == "__main__":
    main()
