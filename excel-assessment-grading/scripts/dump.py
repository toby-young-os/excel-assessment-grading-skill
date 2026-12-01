#!/usr/bin/env python3
"""Write a readable text dump of a candidate's workbook, for manual checking.

Contents: every sheet's non-empty cells and formulas (raw data tabs summarised),
the answers tab in full, all text boxes (written answers), charts with their
series and values, pivot tables, Excel tables, hidden rows and filters.

Usage:
    python3 dump.py SUBMISSION.xlsx OUT_DIR      -> writes OUT_DIR/dump.txt

Standard library only. Never modifies the submission.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlsx_reader import Workbook  # noqa: E402

RAW_HINTS = ("monthly data", "cma_lkup")
MAX_CELLS = 400       # per working tab, to keep the dump readable; the answers tab is always shown in full
BIG_SHEET = 3000      # tabs with more cells than this are treated as pasted data and summarised


def fmt(c):
    v = c.value
    if isinstance(v, float):
        v = round(v, 6)
    return f"{c.ref}: {v!r}" + (f"   [{c.formula}]" if c.formula else "")


def main():
    path, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    wb = Workbook(path)
    L = [f"# Dump of {os.path.basename(path)}", ""]
    L.append("## Sheets")
    for s in wb.sheets:
        info = wb.cells(s["name"])
        L.append(f"- {s['name']} ({s['state']}): {len(info['cells'])} cells, {len(info['hidden_rows'])} hidden rows, "
                 f"autofilter {info['autofilter']}, dimension {info['dimension']}")
    L.append("")
    for s in wb.sheets:
        name = s["name"]
        info = wb.cells(name)
        cells = info["cells"]
        L.append(f"## Sheet: {name}")
        is_answers = "answer" in name.lower()
        if name.lower() in RAW_HINTS or (len(cells) > BIG_SHEET and not is_answers):
            rows = sorted({c.row for c in cells})
            first = set(rows[:4])
            L.append(f"(large tab: {len(cells)} cells in {len(rows)} rows; first rows shown, plus formulas in row 2-3)")
            L += [fmt(c) for c in cells if c.row in first or (c.formula and c.row <= 3)]
            nform = sum(1 for c in cells if c.formula)
            L.append(f"formulas on this tab: {nform}")
        else:
            limit = None if is_answers else MAX_CELLS
            L += [fmt(c) for c in cells[:limit]]
            if limit and len(cells) > limit:
                L.append(f"... {len(cells) - limit} more cells not shown (see verify.py output for the checks)")
        if info["hidden_rows"]:
            hr = sorted(info["hidden_rows"])
            L.append(f"hidden rows: {len(hr)} (first: {hr[:20]})")
        objs = wb.drawing_objects(name)
        for o in sorted(objs, key=lambda o: (o.get("row") or 0)):
            if o["type"] == "textbox":
                L.append(f"[text box at row {o['row']}, col {o['col']}]\n    " + o["text"].replace("\n", "\n    "))
            elif o["type"] == "picture":
                L.append(f"[picture at row {o['row']}: {os.path.basename(o.get('media') or '')}]")
            elif o["type"] == "chart":
                ch = wb.chart(o["part"])
                L.append(f"[chart at row {o['row']}: {'/'.join(ch['types'])}, title {ch['title']!r}]")
                for se in ch["series"]:
                    vals = [round(v, 4) for v in se["val"]]
                    L.append(f"    series {se['name']!r}: values {se['val_ref']} -> {vals or '(none stored)'}; categories {se['cat_ref']}")
        L.append("")
    L.append("## Pivot tables")
    tables = wb.tables()
    for p in wb.pivot_tables():
        src = p.get("source_sheet") or (tables.get(p.get("source_name"), {}).get("sheet"))
        L.append(f"- {p['sheet']} {p['location']}: source {src or p.get('source_name')}!{p.get('source_ref')} | rows {p['row_fields']} "
                 f"| data {p['data_fields']} | stored data: {p['has_records']}")
    L.append("\n## Excel tables")
    for k, t in tables.items():
        L.append(f"- {k}: {t['sheet']}!{t['ref']}")
    L.append("\n## Defined names")
    for n, v in wb.defined_names():
        L.append(f"- {n}: {v}")
    L.append("\n## Document properties")
    for k, v in wb.properties().items():
        L.append(f"- {k}: {v}")
    L.append(f"- Google Sheets markers: {wb.google_markers() or 'none'}")
    with open(os.path.join(out_dir, "dump.txt"), "w") as fh:
        fh.write("\n".join(L))
    print(f"wrote {os.path.join(out_dir, 'dump.txt')} ({len(L)} lines)")


if __name__ == "__main__":
    sys.exit(main())
