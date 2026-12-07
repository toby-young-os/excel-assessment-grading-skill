#!/usr/bin/env python3
"""Synthetic regression tests for the verify.py fixes made after batch 2 (3 Dec 2026).

Builds small test workbooks from the (confidential, git-ignored) exercise template, so no
candidate file is needed, then checks verify.py and build_test_set.py on them:

  1. Instructions stored as cells, not text boxes   -> template variant still detected
  2. Full client-scope data pasted, Sprint filter left on   -> NOT reported as "Sprint rows only"
  3. Control: only Sprint's rows pasted   -> still reported as "Sprint rows only"

The test workbooks are written to a temporary folder and deleted afterwards.

Usage:
    python3 -I tests/scripts/test_verify_fixes.py [templates/exercise-template-2026-08-24.xlsx]
Needs openpyxl.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[2]
VERIFY = ROOT / "excel-assessment-grading/scripts/verify.py"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_test_set import detect_template_variant  # noqa: E402

TEMPLATE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "templates/exercise-template-2026-08-24.xlsx"
INSTRUCTIONS = (ROOT / "excel-assessment-grading/references/exercise-instructions.md").read_text()


def run_verify(path):
    out = Path(path).with_suffix(".json")
    subprocess.run([sys.executable, "-I", str(VERIFY), str(path), "--json", str(out), "--no-text"],
                   check=True, capture_output=True)
    return json.loads(out.read_text())


def scope_rows(wb):
    """All-carrier rows in the client scope (Northeast + MidWest, population > 500,000)."""
    lk = {}
    for cid, region, sub, pops, *_ in wb["cma_lkup"].iter_rows(min_row=2, values_only=True):
        if cid is not None:
            lk[cid] = (region, sub, pops)
    rows = []
    for month, cid, name, winner, wins, *_ in wb["Monthly Data"].iter_rows(min_row=2, values_only=True):
        l = lk.get(cid)
        if l and str(l[0]).lower() in ("northeast", "midwest") and (l[2] or 0) > 500000:
            rows.append([month, cid, name, winner, wins, l[0], l[1], l[2]])
    return rows


def write_wb1(wb, rows, hide_non_sprint=False):
    ws = wb["Workbook 1"]
    ws.delete_rows(1, ws.max_row)
    ws.append(["Month_Year", "cma_id", "cma_name", "Winner", "Wins", "Region", "Subregion", "Pops"])
    for i, r in enumerate(rows, start=2):
        ws.append(r)
        if hide_non_sprint and "sprint" not in str(r[3]).lower():
            ws.row_dimensions[i].hidden = True


def main():
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)

        # 1. Instructions as cells (openpyxl drops the text boxes when it saves, which is what we want)
        wb = openpyxl.load_workbook(TEMPLATE)
        ws = wb["Instructions (New)"]
        for i, para in enumerate([p for p in INSTRUCTIONS.split("\n\n") if p.strip()], start=1):
            ws.cell(row=i, column=1, value=para.strip())
        p1 = tmp / "instructions_in_cells.xlsx"; wb.save(p1)
        v = run_verify(p1)["file_checks"]["template_variant"]
        results.append(("1a verify.py detects the template when the instructions are cells", v == "current", v))
        b = detect_template_variant(p1)
        results.append(("1b build_test_set detects it too", b.startswith("current"), b))

        # 2. Full scope pasted, filter left on showing Sprint only
        wb = openpyxl.load_workbook(TEMPLATE)
        rows = scope_rows(wb)
        write_wb1(wb, rows, hide_non_sprint=True)
        p2 = tmp / "filter_left_on.xlsx"; wb.save(p2)
        q1 = run_verify(p2)["q1"]
        results.append(("2 full data + Sprint filter left on is not 'Sprint rows only'",
                        q1.get("filter_left_on") is True and q1.get("sprint_only") is False
                        and q1.get("status") == "matches client scope",
                        f"rows={q1.get('data_rows')} visible={q1.get('visible_rows')} "
                        f"filter_left_on={q1.get('filter_left_on')} sprint_only={q1.get('sprint_only')} "
                        f"status={q1.get('status')}"))

        # 3. Control: Sprint rows only
        wb = openpyxl.load_workbook(TEMPLATE)
        write_wb1(wb, [r for r in rows if "sprint" in str(r[3]).lower()])
        p3 = tmp / "sprint_only.xlsx"; wb.save(p3)
        q1 = run_verify(p3)["q1"]
        results.append(("3 control: Sprint rows only is still caught",
                        q1.get("sprint_only") is True and not q1.get("filter_left_on"),
                        f"rows={q1.get('data_rows')} sprint_only={q1.get('sprint_only')}"))

    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}  [{detail}]")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
