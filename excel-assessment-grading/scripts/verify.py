#!/usr/bin/env python3
"""Verify a candidate's Opensignal Excel exercise (Part A, Q1-Q6).

Recomputes every expected answer from the candidate's OWN raw data, then checks
what the candidate produced: the filtered dataset (Q1), charts and workings (Q2,
Q6), answer tables (Q3-Q5), pivots, formulas, written answers and what the file
itself allows to be checked. Facts only: the grading judgement is left to the
skill (see SKILL.md).

Usage:
    python3 verify.py SUBMISSION.xlsx [--json OUT.json] [--no-text]

    --json     also write the full result as JSON
    --no-text  leave out candidates' written text (for testing and logs)

Standard library only.
"""
import argparse
import difflib
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlsx_reader import Workbook, parse_range, num_to_col  # noqa: E402

SPRINT = "sprint"
TOL = 0.06          # percentage points, for comparing shares (stored values are exact; this allows typed values rounded to 0.1)
SERIES_TOL = 0.35   # max abs difference (pp) for a 12-month series to count as a match
PLACEHOLDERS = ("short answer here", "written answer here")
ADVANCED_FUNCS = {"LET", "LAMBDA", "FILTER", "CHOOSECOLS", "CHOOSEROWS", "VSTACK", "HSTACK", "SORTBY",
                  "UNIQUE", "SORT", "TAKE", "DROP", "XMATCH", "MAP", "REDUCE", "SCAN", "BYROW", "BYCOL",
                  "TEXTSPLIT", "TOCOL", "TOROW", "WRAPROWS", "SEQUENCE", "QUERY", "ARRAYFORMULA", "SPLIT"}


# ----------------------------------------------------------------------------- helpers
def col_letter(n):
    """1 -> A, 27 -> AA."""
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def as_pct(v):
    """Candidate value -> percent units (0.138 and 13.8 both -> 13.8)."""
    return v * 100 if abs(v) <= 1.5 else v


def close(v, target, tol=TOL):
    return v is not None and target is not None and abs(as_pct(v) - target) <= tol


def series_pct(vals):
    vals = [v for v in vals if is_num(v)]
    if not vals:
        return []
    return [v * 100 for v in vals] if max(abs(v) for v in vals) <= 1.5 else list(vals)


def find_header(cells_by_row, wanted, max_rows=40):
    """Find a header row containing the wanted column names. Returns (row, {key: col}) or (None, {}).

    Near-miss spellings (e.g. 'Suibregion') are accepted; they are listed in
    find_header.loose as {key: header text} so the output can say a header was matched loosely.
    """
    best, best_loose = (None, {}), {}
    for r in sorted(cells_by_row)[:max_rows]:
        found, loose = {}, {}
        for c in cells_by_row[r]:
            if isinstance(c.value, str):
                n = norm(c.value).replace(" ", "")
                for key, aliases in wanted.items():
                    if key in found:
                        continue
                    if any(n == a for a in aliases):
                        found[key] = c.col
                    elif len(n) >= 5 and difflib.get_close_matches(n, [a for a in aliases if len(a) >= 5], n=1, cutoff=0.85):
                        found[key] = c.col
                        loose[key] = c.value
        if len(found) > len(best[1]):
            best, best_loose = (r, found), loose
        if len(found) == len(wanted):
            break
    find_header.loose = best_loose
    return best


find_header.loose = {}


def rows_of(wb, sheet):
    by_row = defaultdict(list)
    for c in wb.cells(sheet)["cells"]:
        by_row[c.row].append(c)
    return by_row


MD_COLS = {"month": ("monthyear", "month", "date"), "cma_id": ("cmaid",), "cma_name": ("cmaname", "cma"),
           "winner": ("winner", "carrier"), "wins": ("wins",)}
LK_COLS = {"cma_id": ("cmaid",), "region": ("region", "division"), "sub": ("subregion",),
           "pops": ("pops", "population", "pop")}


def read_table(wb, sheet, wanted, required):
    by_row = rows_of(wb, sheet)
    hr, cols = find_header(by_row, wanted)
    if hr is None or not all(k in cols for k in required):
        return None
    out = []
    for r in sorted(by_row):
        if r <= hr:
            continue
        rec = {}
        for c in by_row[r]:
            for k, col in cols.items():
                if c.col == col:
                    rec[k] = c.value
        if any(v is not None for v in rec.values()):
            rec["_row"] = r
            out.append(rec)
    return {"sheet": sheet, "header_row": hr, "cols": cols, "rows": out}


def locate_raw(wb):
    """Find Monthly Data and cma_lkup by name first, then by content."""
    def pick(prefer, wanted, required):
        names = [s["name"] for s in wb.sheets]
        order = [n for n in names if norm(n) == norm(prefer)] + [n for n in names if norm(n) != norm(prefer)]
        for n in order:
            t = read_table(wb, n, wanted, required)
            if t and len(t["rows"]) > 100:
                return t
        return None
    md = pick("Monthly Data", MD_COLS, ("cma_id", "winner", "wins", "month"))
    lk = pick("cma_lkup", LK_COLS, ("cma_id", "region", "pops"))
    return md, lk


def month_of(v):
    """Excel serial date or text -> month 1..12 (2014)."""
    if is_num(v):
        # Excel serial: 2014-01-01 = 41640
        import datetime
        try:
            d = datetime.date(1899, 12, 30) + datetime.timedelta(days=int(v))
            return d.month if d.year == 2014 else None
        except OverflowError:
            return None
    if isinstance(v, str):
        m = re.search(r"(\d{4})-(\d{2})", v)
        if m and m.group(1) == "2014":
            return int(m.group(2))
        for i, mn in enumerate(("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"), 1):
            if mn in v.lower():
                return i
    return None


# ----------------------------------------------------------------------------- recompute
class Data:
    """The candidate's raw data, joined, with recomputation helpers."""

    def __init__(self, md, lk):
        lkmap = {}
        for r in lk["rows"]:
            if r.get("cma_id") is not None:
                lkmap[r["cma_id"]] = r
        self.lookup = lkmap
        self.rows = []
        for r in md["rows"]:
            l = lkmap.get(r.get("cma_id"))
            if l is None or not is_num(r.get("wins")):
                continue
            self.rows.append({
                "m": month_of(r.get("month")), "cma_id": r["cma_id"], "cma": str(r.get("cma_name") or ""),
                "winner": str(r.get("winner") or ""), "wins": float(r["wins"]),
                "region": norm(l.get("region")), "sub": str(l.get("sub") or ""), "pops": l.get("pops") or 0})
        self.md_rows = len(md["rows"])
        self.cma_names = {r["cma_id"]: r["cma"] for r in self.rows}
        self.subregions = sorted({r["sub"] for r in self.rows if r["sub"]})

    @staticmethod
    def share(rows):
        tot = sum(r["wins"] for r in rows)
        return 100 * sum(r["wins"] for r in rows if SPRINT in r["winner"].lower()) / tot if tot else None

    def scope(self, regions=("northeast", "midwest"), min_pop=500000):
        return [r for r in self.rows if (regions is None or r["region"] in regions) and
                (min_pop is None or (is_num(r["pops"]) and r["pops"] > min_pop))]

    def monthly(self, rows):
        by = defaultdict(list)
        for r in rows:
            by[r["m"]].append(r)
        return [round(self.share(by[m]), 2) if by[m] else None for m in range(1, 13)]

    def reference_series(self):
        client = self.scope()
        ny = [r for r in client if r["cma_id"] == 1]
        return {
            "client-filtered (correct)": self.monthly(client),
            "nationwide (unfiltered)": self.monthly(self.rows),
            "regions only, no population filter": self.monthly(self.scope(min_pop=None)),
            "Northeast only": self.monthly(self.scope(regions=("northeast",))),
            "Midwest only": self.monthly(self.scope(regions=("midwest",))),
            "New York, NY CMA": self.monthly(ny),
        }

    def cma_shares(self, rows, month):
        by = defaultdict(list)
        for r in rows:
            if r["m"] == month:
                by[r["cma_id"]].append(r)
        return {k: self.share(v) for k, v in by.items()}

    def wrong_share_definitions(self, rows, month):
        """Common wrong 'win share' definitions per CMA, in percent, for diagnosing Q3/Q4 values."""
        mrows = [r for r in rows if r["m"] == month]
        sprint_total = sum(r["wins"] for r in mrows if SPRINT in r["winner"].lower())
        all_total = sum(r["wins"] for r in mrows)
        by = defaultdict(list)
        for r in mrows:
            by[r["cma_id"]].append(r)
        out = {}
        for k, g in by.items():
            s = sum(r["wins"] for r in g if SPRINT in r["winner"].lower())
            pop = g[0]["pops"] or 0
            out[k] = {
                "Sprint win distribution (market's Sprint wins / all Sprint wins in scope)": 100 * s / sprint_total if sprint_total else None,
                "market's Sprint wins / all carriers' wins in scope": 100 * s / all_total if all_total else None,
                "Sprint wins / population": 100 * s / pop if pop else None,
            }
        return out

    def quarter(self, rows, months, key="sub", averaged=False):
        out = {}
        groups = defaultdict(list)
        for r in rows:
            if r["m"] in months:
                groups[r[key]].append(r)
        for k, g in groups.items():
            if averaged:
                ms = [self.share([x for x in g if x["m"] == m]) for m in months]
                ms = [x for x in ms if x is not None]
                out[k] = sum(ms) / len(ms) if ms else None
            else:
                out[k] = self.share(g)
        return out


# ----------------------------------------------------------------------------- name matching
class Names:
    def __init__(self, data):
        self.cmas = {norm(n): (cid, n) for cid, n in data.cma_names.items()}
        self.subs = {norm(s): s for s in data.subregions}

    def match_cma(self, text):
        n = norm(text)
        # Market names are short; long text is a sentence (e.g. a written answer typed into a cell).
        if not n or len(str(text)) > 70 or len(n.split()) > 9:
            return None
        if n in self.cmas:
            return self.cmas[n]
        cands = [v for k, v in self.cmas.items() if k.startswith(n) or n.startswith(k)]
        if len(cands) == 1:
            return cands[0]
        toks = set(n.split())
        if len(toks) >= 2:
            scored = sorted(((len(toks & set(k.split())), v) for k, v in self.cmas.items()), key=lambda x: -x[0])
            if scored and scored[0][0] >= 2 and (len(scored) == 1 or scored[1][0] < scored[0][0]):
                return scored[0][1]
        return None

    def match_sub(self, text):
        n = norm(text)
        if len(str(text)) > 70:
            return None
        if n in self.subs:
            return self.subs[n]
        c = [v for k, v in self.subs.items() if k.startswith(n) or n.startswith(k)] if len(n) > 4 else []
        return c[0] if len(c) == 1 else None


# ----------------------------------------------------------------------------- sections
def find_sheet(wb, patterns):
    for p in patterns:
        for s in wb.sheets:
            if re.search(p, s["name"], re.I):
                return s["name"]
    return None


def check_q1(wb, data, names):
    sheet = find_sheet(wb, [r"^work\s*book\s*1$", r"^work\s*book\s*1\b", r"^wb\s*1\b"])
    res = {"sheet": sheet, "expected_rows": len(data.scope())}
    if not sheet:
        res["status"] = "no Workbook 1 tab found"
        return res
    info = wb.cells(sheet)
    by_row = rows_of(wb, sheet)
    wanted = dict(MD_COLS); wanted.update({k: v for k, v in LK_COLS.items() if k != "cma_id"})
    hr, cols = find_header(by_row, wanted)
    res["header_row"] = hr
    res["columns_found"] = sorted(cols)
    res["headers_matched_loosely"] = dict(find_header.loose)
    res["total_columns"] = sorted({str(c.value) for c in by_row.get(hr, []) if isinstance(c.value, str) and "total" in c.value.lower()}) if hr else []
    res["subregion_present"] = "sub" in cols
    res["autofilter"] = info["autofilter"]
    if hr is None or "winner" not in cols:
        res["status"] = "could not find a data table with a Winner column"
        res["non_empty_cells"] = len(info["cells"])
        return res
    rows = []
    for r in sorted(by_row):
        if r <= hr:
            continue
        rec = {k: next((c.value for c in by_row[r] if c.col == col), None) for k, col in cols.items()}
        if any(v is not None for v in rec.values()):
            rec["_hidden"] = r in info["hidden_rows"]
            rows.append(rec)
    vis = [r for r in rows if not r["_hidden"]]
    res["data_rows"], res["visible_rows"], res["hidden_rows"] = len(rows), len(vis), len(rows) - len(vis)
    winners = Counter(str(r.get("winner")) for r in vis)
    res["winners"] = dict(winners)
    winners_all = Counter(str(r.get("winner")) for r in rows)
    visible_sprint_only = len(winners) == 1 and SPRINT in next(iter(winners)).lower()
    # A filter left switched on can hide the other carriers even though the full, correct data was pasted.
    # Only the classic mistake (Sprint rows are all there is) counts as Sprint-only.
    res["filter_left_on"] = (visible_sprint_only and len(winners_all) > 1 and len(rows) == res["expected_rows"])
    res["sprint_only"] = visible_sprint_only and not res["filter_left_on"]
    if res["filter_left_on"]:
        vis = rows      # judge the scope on the full pasted data
    # scope of visible rows, via the candidate's own columns or the lookup
    regs, pops = Counter(), []
    for r in vis:
        l = data.lookup.get(r.get("cma_id"))
        reg = norm(r.get("region")) if r.get("region") else (norm(l.get("region")) if l else None)
        pop = r.get("pops") if is_num(r.get("pops")) else (l.get("pops") if l else None)
        regs[reg] += 1
        if is_num(pop):
            pops.append(pop)
    res["regions_visible"] = dict(regs)
    res["min_population_visible"] = min(pops) if pops else None
    issues = []
    if res["sprint_only"]:
        issues.append("Sprint rows only: win share needs all carriers' wins, so check whether the candidate kept "
                      "carrier totals elsewhere (a helper column or another tab) before concluding"
                      + (f" (possible totals column: {', '.join(res['total_columns'])})" if res.get("total_columns") else ""))
    if pops and min(pops) <= 500000:
        issues.append("population filter missing or wrong (smallest population %s)" % format(int(min(pops)), ","))
    if set(regs) - {"northeast", "midwest", None}:
        issues.append("regions outside Northeast/Midwest present")
    if not {"northeast", "midwest"} <= set(regs):
        issues.append("Northeast or Midwest missing")
    if not res["subregion_present"]:
        issues.append("SubRegion not appended (needed for Q5)")
    if res["filter_left_on"]:
        issues.append(f"full data present ({len(rows):,} rows, all carriers), but a filter was left switched on so only "
                      f"{res['visible_rows']:,} Sprint rows show; not the Sprint-only mistake")
    elif res["hidden_rows"]:
        issues.append(f"{res['hidden_rows']} hidden rows: filter applied by hiding rows (check downstream pivots)")
    res["issues"] = issues
    res["status"] = "matches client scope" if (len(vis) == res["expected_rows"] and not res["sprint_only"]
                                              and not [i for i in issues if "hidden" not in i and "SubRegion" not in i
                                                          and "filter was left switched on" not in i]) \
        else "differs from client scope"
    return res


def answers_layout(wb):
    sheet = find_sheet(wb, [r"^answers", r"answer"])
    labels = {}
    if not sheet:
        return None, labels
    for c in wb.cells(sheet)["cells"]:
        if isinstance(c.value, str):
            m = re.match(r"^\s*([1-6])\)", c.value)
            if m and m.group(1) not in labels:
                labels[m.group(1)] = c.row
    return sheet, labels


def region_rows(labels, q, max_row=10**6):
    start = labels.get(str(q))
    if start is None:
        return None
    nxt = [labels[k] for k in labels if labels[k] > start]
    return start, (min(nxt) - 1 if nxt else max_row)


def row_items(grid_rows, r):
    cells = sorted(grid_rows.get(r, []), key=lambda c: c.col)
    return cells


def check_tables(wb, data, names, sheet, labels, data_sheets=None):
    out = {}
    by_row = rows_of(wb, sheet) if sheet else {}
    client = data.scope()
    ne = [r for r in client if r["region"] == "northeast"]
    aug, jul = data.cma_shares(ne, 8), data.cma_shares(ne, 7)
    aug_all = data.cma_shares([r for r in data.rows if r["region"] == "northeast"], 8)
    expected5 = [k for k, _ in sorted(aug.items(), key=lambda kv: kv[1])[:5]]
    out["expected_q3"] = [(data.cma_names[k], round(aug[k], 2)) for k in expected5]

    def entries(q):
        rr = region_rows(labels, q)
        if not rr:
            return []
        found = []
        for r in range(rr[0], rr[1] + 1):
            cells = row_items(by_row, r)
            for i, c in enumerate(cells):
                if isinstance(c.value, str):
                    cm = names.match_cma(c.value)
                    sb = names.match_sub(c.value) if not cm else None
                    if cm or sb:
                        nums = [x for x in cells[i + 1:] if is_num(x.value)]
                        found.append({"row": r, "text_cell": c.ref, "cma": cm, "sub": sb,
                                      "values": [x.value for x in nums],
                                      "formulas": [bool(x.formula) for x in nums]})
                        break
        return found

    ne_all = [r for r in data.rows if r["region"] == "northeast"]
    jul_all = data.cma_shares(ne_all, 7)
    wrong_aug, wrong_jul = data.wrong_share_definitions(ne, 8), data.wrong_share_definitions(ne, 7)

    # Hidden rows anywhere in the working tabs: SUM/SUMIF over a filtered range also counts them.
    hidden_sheets = [s["name"] for s in wb.sheets
                     if s["name"] not in (data_sheets or ()) and wb.cells(s["name"])["hidden_rows"]]

    def diagnose(v, cid, correct, wrong, other):
        """Why doesn't value v match this market? Checks wrong definitions, other markets' values,
        and hidden-row effects. Matching is strict (relative 1%), so tiny values can't match by chance."""
        if v is None or close(v, correct.get(cid)):
            return None
        p = as_pct(v)
        for name, val in wrong.get(cid, {}).items():
            if val and abs(p - val) <= 0.01 * abs(val):
                return name
        if p >= 1:      # only realistic shares can 'belong' to another market
            # Only markets the candidate listed in the same table (the misaligned-labels pattern); matching
            # against every market would find chance coincidences.
            hits = [k for k, val in other.items() if k != cid and k in table_cids and val and val >= 1
                    and abs(p - val) <= 0.01]
            if len(hits) == 1:
                return f"value belongs to another market: {data.cma_names.get(hits[0])} (labels and values misaligned?)"
        if hidden_sheets and (p < 1 or p > 60):
            return ("impossible value; the workbook has hidden rows (" + ", ".join(hidden_sheets[:3]) +
                    "), and SUM/SUMIF over a filtered range also counts hidden rows")
        return None

    # Q3
    q3 = entries(3)
    q4 = entries(4)
    table_cids = {e['cma'][0] for e in q3 + q4 if e['cma']}   # markets named in the Q3/Q4 tables
    res3 = {"rows_found": len(q3), "items": []}
    for e in q3:
        it = {"row": e["row"]}
        if e["cma"]:
            cid, nm = e["cma"]
            it.update(cma=nm, population_over_500k=(data.lookup.get(cid, {}).get("pops") or 0) > 500000,
                      in_expected_five=cid in expected5, expected_aug=round(aug_all.get(cid), 2) if aug_all.get(cid) is not None else None)
            v = e["values"][0] if e["values"] else None
            it["value"] = v
            it["value_matches"] = close(v, aug_all.get(cid)) if v is not None else None
            it["value_is_formula"] = e["formulas"][0] if e["formulas"] else None
            it["diagnosis"] = diagnose(v, cid, aug_all, wrong_aug, aug_all)
        else:
            it.update(wrong_unit_subregion=e["sub"], value=e["values"][0] if e["values"] else None)
        res3["items"].append(it)
    got = {e["cma"][0] for e in q3 if e["cma"]}
    res3["correct_markets"] = len(got & set(expected5))
    res3["subregions_given"] = sum(1 for e in q3 if e["sub"])
    res3["small_markets_given"] = sum(1 for it in res3["items"] if it.get("population_over_500k") is False)
    out["q3"] = res3

    # Q4
    res4 = {"rows_found": len(q4), "items": []}
    for e in q4:
        it = {"row": e["row"]}
        if not e["cma"]:
            it["wrong_unit_subregion"] = e["sub"]
            res4["items"].append(it); continue
        cid, nm = e["cma"]
        j = data.cma_shares([r for r in data.rows if r["region"] == "northeast"], 7).get(cid)
        a = aug_all.get(cid)
        vals = e["values"]
        it.update(cma=nm, in_expected_five=cid in expected5, values=vals, expected_jul=round(j, 2) if j else None,
                  expected_aug=round(a, 2) if a else None)
        if j and a:
            pc, pp, ratio = 100 * (a / j - 1), a - j, 100 * a / j
            it["expected_pct_change"] = round(pc, 1)
            ch = vals[2] if len(vals) >= 3 else (vals[-1] if vals else None)
            it["jul_matches"] = close(vals[0], j) if len(vals) >= 2 else None
            it["aug_matches"] = close(vals[1], a) if len(vals) >= 2 else None
            if len(vals) >= 2:
                # July and August swapped on this row? Check before blaming other markets.
                it["jul_aug_swapped"] = (not it["jul_matches"] and not it["aug_matches"]
                                         and close(vals[0], a) and close(vals[1], j))
                if not it["jul_aug_swapped"]:
                    it["jul_diagnosis"] = diagnose(vals[0], cid, jul_all, wrong_jul, jul_all)
                    it["aug_diagnosis"] = diagnose(vals[1], cid, aug_all, wrong_aug, aug_all)
            # Which formula did the candidate apply to THEIR OWN Jul/Aug values?
            if len(vals) >= 3 and vals[0]:
                J, A, C = vals[0], vals[1], vals[2]
                own = {"(Aug - Jul) / Jul (percent change)": (A - J) / J, "Aug - Jul (difference)": A - J,
                       "Aug / Jul (ratio)": A / J, "(Aug - Jul) / Aug (wrong base)": (A - J) / A if A else None}
                it["formula_on_own_values"] = next(
                    (k for k, x in own.items() if x is not None and (abs(C - x) <= max(1e-4, 0.005 * abs(x))
                                                                     or abs(C - 100 * x) <= max(0.01, 0.005 * abs(100 * x)))), "not recognised")
            kind = None
            if ch is not None:
                if close(ch, pc, 0.25):
                    kind = "percent change (correct)"
                elif abs(as_pct(ch) - pp) <= 0.25 or abs(ch - pp) <= 0.25:
                    kind = "percentage-point difference"
                elif abs(ch - ratio) <= 0.3 or abs(ch * 100 - ratio) <= 0.3:
                    kind = "ratio new/old (x100)"
                elif abs(ch - 100 * (j / a - 1)) <= 0.3 or abs(ch * 100 - 100 * (j / a - 1)) <= 0.3:
                    kind = "wrong base (divided by August)"
                else:
                    kind = "not recognised"
            it["change_value"], it["change_kind"] = ch, kind
        res4["items"].append(it)
    out["q4"] = res4
    out["q3_q4_aug_consistent"] = None
    if q3 and q4:
        m3 = {e["cma"][0]: e["values"][0] for e in q3 if e["cma"] and e["values"]}
        m4 = {e["cma"][0]: e["values"][1] for e in q4 if e["cma"] and len(e["values"]) >= 2}
        common = set(m3) & set(m4)
        if common:
            out["q3_q4_aug_consistent"] = all(abs(as_pct(m3[k]) - as_pct(m4[k])) <= 0.05 for k in common)

    # Q5
    mw = [r for r in client if r["region"] == "midwest"]
    q2s, q3s = data.quarter(mw, (4, 5, 6)), data.quarter(mw, (7, 8, 9))
    q2a, q3a = data.quarter(mw, (4, 5, 6), averaged=True), data.quarter(mw, (7, 8, 9), averaged=True)
    mw_nopop = [r for r in data.rows if r["region"] == "midwest"]
    q2n, q3n = data.quarter(mw_nopop, (4, 5, 6)), data.quarter(mw_nopop, (7, 8, 9))
    best = max(q3s, key=lambda k: q3s[k]) if q3s else None
    out["expected_q5"] = {"subregion": best, "q2": round(q2s[best], 2), "q3": round(q3s[best], 2),
                          "pct_change": round(100 * (q3s[best] / q2s[best] - 1), 2)} if best else None
    q5 = entries(5)
    res5 = {"rows_found": len(q5), "items": []}
    for e in q5:
        it = {"row": e["row"], "values": e["values"]}
        if e["sub"]:
            s = e["sub"]; it["subregion"] = s; it["is_expected"] = s == best
            vals = e["values"]
            if s in q3s and len(vals) >= 2:
                it["q2_matches"], it["q3_matches"] = close(vals[0], q2s[s]), close(vals[1], q3s[s])
                it["matches_averaged_monthly"] = close(vals[0], q2a.get(s)) and close(vals[1], q3a.get(s))
                it["matches_no_population_filter"] = close(vals[0], q2n.get(s)) and close(vals[1], q3n.get(s))
                if len(vals) >= 3:
                    pc = 100 * (q3s[s] / q2s[s] - 1)
                    it["change_matches"] = close(vals[2], pc, 0.25)
                    it["change_is_pp"] = abs(as_pct(vals[2]) - (q3s[s] - q2s[s])) <= 0.25
        elif e["cma"]:
            it["wrong_unit_cma"] = e["cma"][1]
        res5["items"].append(it)
    out["q5"] = res5
    return out


def classify_series(vals, refs):
    pct = series_pct(vals)
    if len(pct) != 12:
        if pct and max(pct) > 150:
            return "raw counts (not shares)"
        return f"{len(pct)} points (not a 12-month series)" if pct else \
            "no values stored (chart cache and referenced cells are empty)"
    if max(pct) > 150:
        return "raw counts (not shares)"
    best, bd = None, 9e9
    for name, ref in refs.items():
        if None in ref:
            continue
        d = max(abs(a - b) for a, b in zip(pct, ref))
        if d < bd:
            best, bd = name, d
    if bd <= SERIES_TOL:
        return best
    if all(17 <= v <= 23 for v in pct):
        return "flat near 20% (numerator not Sprint-specific)"
    return "none of the standard references"


def resolve_ref(wb, ref):
    """Values of a chart range like 'Workbook 2'!$B$4:$B$15 read from the cells (when the chart stores none)."""
    m = re.match(r"^\(?'?(.+?)'?!\$?([A-Z]+\$?\d+(?::\$?[A-Z]+\$?\d+)?)\)?$", (ref or "").strip())
    if not m or not wb.sheet(m.group(1).replace("''", "'")):
        return []
    rng = parse_range(m.group(2))
    if not rng:
        return []
    c1, r1, c2, r2 = rng
    grid = wb.grid(m.group(1).replace("''", "'"))
    return [grid[(r, c)].value for r in range(r1, r2 + 1) for c in range(c1, c2 + 1)
            if (r, c) in grid and grid[(r, c)].is_number()]


def check_charts(wb, data, sheet, labels):
    refs = data.reference_series()
    out = {"reference_series": refs, "charts": [], "chart_pictures": []}
    q3row, q6row = labels.get("3"), labels.get("6")
    for s in wb.sheets:
        for o in wb.drawing_objects(s["name"]):
            where = s["name"]
            slot = None
            if s["name"] == sheet and o.get("row"):
                if q3row and o["row"] < q3row:
                    slot = "Q2"
                elif q6row and o["row"] >= q6row:
                    slot = "Q6"
            if o["type"] == "chart":
                ch = wb.chart(o["part"])
                out["charts"].append({
                    "sheet": where, "row": o["row"], "slot": slot, "types": ch["types"], "title": ch["title"],
                    "series": [{"name": x["name"], "val_ref": x["val_ref"],
                                "values_from": "chart" if x["val"] else ("cells" if resolve_ref(wb, x["val_ref"]) else "none"),
                                "points": len(x["val"] or resolve_ref(wb, x["val_ref"])),
                                "matches": classify_series(x["val"] or resolve_ref(wb, x["val_ref"]), refs)}
                               for x in ch["series"]]})
            elif o["type"] == "picture" and o.get("media") and (re.search(r"Chart\d*\.png$", o["media"] or "")
                                                                 or (o.get("row") or 0) > 3):
                out["chart_pictures"].append({"sheet": where, "row": o["row"], "slot": slot,
                                              "media": os.path.basename(o["media"])})
    return out


def find_series_runs(wb, sheets, refs):
    """Runs of 12 numbers (in a row or column) that match a reference series."""
    hits = []
    areas = defaultdict(list)
    for p in wb.pivot_tables():
        rng = parse_range(p.get("location"))
        if rng:
            areas[p["sheet"]].append(rng)
    inside = lambda sh, c: any(r1 <= c.row <= r2 and c1 <= c.col <= c2 for c1, r1, c2, r2 in areas.get(sh, []))
    for sh in sheets:
        grid = wb.grid(sh)
        for (r, c), cell in grid.items():
            for dr, dc in ((1, 0), (0, 1)):
                run = []
                for k in range(12):
                    x = grid.get((r + dr * k, c + dc * k))
                    if x is None or not x.is_number():
                        break
                    run.append(x)
                if len(run) == 12:
                    kind = classify_series([x.value for x in run], refs)
                    if kind in refs or (kind.startswith("flat") and not re.match(r"^(work\s*book|wb)\s*1\b", sh, re.I)):
                        end = run[-1].ref
                        hits.append({"sheet": sh, "range": f"{cell.ref}:{end}", "matches": kind,
                                     "formulas": sum(1 for x in run if x.formula),
                                     "inside_pivot": all(inside(sh, x) for x in run)})
    # de-duplicate overlapping runs
    seen, out = set(), []
    for h in hits:
        key = (h["sheet"], h["matches"])
        if key not in seen:
            seen.add(key); out.append(h)
    return out


def check_workings(wb, data):
    refs = data.reference_series()
    wbs = lambda n: [s["name"] for s in wb.sheets if re.search(r"(work\s*book|wb|worksheet)\s*%d\b" % n, s["name"], re.I)]
    return {
        "q2_workings": find_series_runs(wb, wbs(2) + wbs(1), refs),
        "q6_workings": find_series_runs(wb, wbs(6), refs),
    }


def check_pivots(wb):
    pts = wb.pivot_tables()
    tables = wb.tables()
    for p in pts:
        if not p.get("source_sheet") and p.get("source_name") in tables:      # source given as a table name
            t = tables[p["source_name"]]
            p["source_sheet"], p["source_ref"] = t["sheet"], p.get("source_ref") or t["ref"]
        src = p.get("source_sheet")
        if src and wb.sheet(src):
            info = wb.cells(src)
            p["source_hidden_rows"] = len(info["hidden_rows"])
            p["source_autofilter"] = info["autofilter"]
    return {"count": len(pts), "with_records": sum(1 for p in pts if p["has_records"]), "tables": pts}


def check_formulas(wb, pivots, raw_sheets, answers_sheet):
    funcs, lengths, per_sheet, iferror = Counter(), [], Counter(), 0
    pivot_areas = defaultdict(list)
    for p in pivots["tables"]:
        rng = parse_range(p.get("location"))
        if rng:
            pivot_areas[p["sheet"]].append(rng)
    const_nums, formula_nums = Counter(), Counter()
    helper = []
    for s in wb.sheets:
        name = s["name"]
        for c in wb.cells(name)["cells"]:
            if c.formula:
                per_sheet[name] += 1
                f = c.formula
                for fn in re.findall(r"([A-Z][A-Z0-9\.]+)\(", f.upper()):
                    fn = fn.replace("_XLFN.", "").replace("_XLWS.", "")
                    funcs[fn] += 1
                iferror += len(re.findall(r"IFERROR\(", f.upper()))
                if name not in raw_sheets or c.col > 5:
                    lengths.append((len(f), name, c.ref, f[:300]))
                if name in raw_sheets and c.col > 5 and c.row <= 3:
                    helper.append((name, c.ref, f[:200]))
            in_pivot = any(r1 <= c.row <= r2 and c1 <= c.col <= c2 for c1, r1, c2, r2 in pivot_areas.get(name, []))
            if c.is_number() and not in_pivot and name not in raw_sheets and not re.match(r"^work\s*book\s*1$", name, re.I):
                (formula_nums if c.formula else const_nums)[name] += 1
    lengths.sort(reverse=True)
    return {
        "formulas_per_sheet": dict(per_sheet),
        "functions": dict(funcs.most_common()),
        "advanced_functions": {k: v for k, v in funcs.items() if k in ADVANCED_FUNCS},
        "iferror_count": iferror,
        "longest_formulas": [{"length": l, "sheet": s, "cell": r, "formula": f} for l, s, r, f in lengths[:5]],
        "formulas_over_150_chars": sum(1 for l in lengths if l[0] > 150),
        "raw_data_helper_formulas": [{"sheet": s, "cell": r, "formula": f} for s, r, f in helper[:6]],
        "typed_numbers_outside_pivots": dict(const_nums),
        "formula_numbers_outside_pivots": dict(formula_nums),
    }


def check_written(wb, sheet, labels, with_text=True):
    if not sheet:
        return {"status": "no answers sheet"}
    boxes = sorted([o for o in wb.drawing_objects(sheet) if o["type"] == "textbox"], key=lambda o: (o["row"] or 0))
    q6row, q3row = labels.get("6"), labels.get("3")
    prompt_re = re.compile(r"^\s*(3a|3b|4a|4b|5a)\)", re.I)
    # Prompt positions (from the template's prompt text boxes, or prompt text typed in cells): (top row, bottom row, label).
    prompts = [(b["row"] or 0, b.get("row_to") or b["row"] or 0, prompt_re.match(b["text"]).group(1).lower(), b.get("col"))
               for b in boxes if prompt_re.match(b["text"])]
    # Written answers can also be typed into cells: long text on the answers tab below Q3's label.
    cell_answers = []
    for c in wb.cells(sheet)["cells"]:
        if isinstance(c.value, str) and not c.formula:
            if prompt_re.match(c.value):
                prompts.append((c.row, c.row, prompt_re.match(c.value).group(1).lower(), c.col))
            elif len(c.value.strip()) >= 40 and len(c.value.split()) >= 8 and (q3row is None or c.row > q3row) \
                    and not re.match(r"^\s*[1-6]\)", c.value):
                cell_answers.append({"type": "cell", "row": c.row, "col": c.col, "ref": c.ref, "text": c.value.strip()})
    prompts.sort()

    def slot_for(row, row_to=None, col=None):
        """Assign an answer to the nearest prompt label. Answers normally sit below their prompt, but some
        candidates put the answer just above it, so a prompt up to 3 rows below the answer wins when it is
        closer than the prompt above. When prompts sit side by side (e.g. 3a and 3b in different columns),
        a prompt in the same column (within one column) is preferred. Returns (slot, how)."""
        row_to = row_to or row
        if q6row and row >= q6row:
            return "q6_commentary", "below the Q6 label"

        def off(pcol):   # 0 when in the same column (or column unknown), else 1
            return 0 if col is None or pcol is None or abs(pcol - col) <= 1 else 1
        def pick(cands):
            """Nearest by rows; among prompts side by side with the nearest (within 3 rows of it), prefer the
            same column."""
            if not cands:
                return None
            nearest = min(d for d, _, _ in cands)
            group = [(off(pc), d, label) for d, label, pc in cands if d - nearest <= 3]
            o, d, label = min(group)
            return d, label, o
        a = pick([(row - bottom, label, pc) for top, bottom, label, pc in prompts if top <= row])
        b = pick([(top - row_to, label, pc) for top, bottom, label, pc in prompts if top > row_to and top - row_to <= 3])
        if b and (a is None or b[0] < a[0]):
            return b[1], f"prompt {b[1]} is {b[0]} row(s) below"
        if a:
            return a[1], f"below prompt {a[1]}"
        return "unassigned", "no prompt label nearby"

    slots = defaultdict(list)
    for b in boxes:
        if not prompt_re.match(b["text"]):
            slot, how = slot_for(b["row"] or 0, b.get("row_to"), b.get("col"))
            b = dict(b, how=how, location=f"text box at {sheet}!{col_letter(b.get('col') or 1)}{b['row'] or 0}")
            slots[slot].append(b)
    for c in cell_answers:
        slot, how = slot_for(c["row"], None, c.get("col"))
        slots[slot].append(dict(c, how=how, location=f"{sheet}!{c['ref']}"))
    out = {}
    for slot in ("3a", "3b", "4a", "4b", "5a", "q6_commentary", "unassigned"):
        bs = slots.get(slot, [])
        text = "\n".join(b["text"] for b in bs).strip()
        placeholder = bool(text) and norm(text).startswith(PLACEHOLDERS) and len(text) < 40
        words = len(text.split()) if text and not placeholder else 0
        entry = {"present": bool(words), "placeholder_left": placeholder, "words": words,
                 "rows": [b["row"] for b in bs],
                 "sources": sorted({("cell " + b["ref"]) if b["type"] == "cell" else "text box" for b in bs}),
                 "locations": [b["location"] for b in bs],
                 "assigned_by": sorted({b["how"] for b in bs})}
        if with_text and words:
            entry["text"] = text
        if bs or slot not in ("unassigned",):
            out[slot] = entry
    texts = {k: norm("\n".join(b["text"] for b in slots.get(k, []))) for k in ("3b", "4b", "5a")}
    dup = []
    keys = [k for k in texts if len(texts[k]) > 30]
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if difflib.SequenceMatcher(None, texts[a], texts[b]).ratio() > 0.85:
                dup.append(f"{a}~{b}")
    out["near_identical"] = dup
    # Mechanical signals for the written-answers flag (attention to detail). Judgement stays with the reviewer
    # and the model: bullets, shorthand and isolated typos are deliberately NOT detected here.
    sig = []
    for k in ("3a", "3b", "4a", "4b", "5a"):
        e = out.get(k, {})
        if e.get("placeholder_left"):
            sig.append({"question": k, "location": ", ".join(e.get("locations", [])) or "Answers tab", "signal": "placeholder text left in"})
        elif not e.get("present"):
            sig.append({"question": k, "location": "Answers tab (no answer found near the prompt)", "signal": "answer missing"})
    for pair in dup:
        a, b = pair.split("~")
        sig.append({"question": f"{a}, {b}", "location": "; ".join(out[a]["locations"] + out[b]["locations"]),
                    "signal": "near-identical text pasted across answers"})
    e5 = out.get("5a", {})
    if e5.get("present") and not re.search(r"\bdata", " ".join(b["text"] for b in slots.get("5a", [])), re.I):
        sig.append({"question": "5a", "location": ", ".join(e5.get("locations", [])),
                    "signal": "the 'which data sets would you add' part may be unanswered (no mention of data)"})
    out["attention_signals"] = sig
    alltext = " ".join(b["text"] for b in boxes)
    out["style_counts"] = {
        "transition_words": len(re.findall(r"\b(additionally|furthermore|moreover|overall|in conclusion|notably)\b", alltext, re.I)),
        "em_dashes": alltext.count("—"),
        "enumerations": len(re.findall(r"\b(first|second|third|finally)\b,?", alltext, re.I)),
    }
    return out


def check_file(wb, pivots, charts):
    props = wb.properties()
    instr = find_sheet(wb, [r"instruction"])
    itext = ""
    if instr:
        # The instructions are normally text boxes, but some exports (e.g. via Google Sheets) turn them into cells.
        itext = " ".join(o["text"] for o in wb.drawing_objects(instr) if o["type"] == "textbox")
        itext += " " + " ".join(str(c.value) for c in wb.cells(instr)["cells"] if isinstance(c.value, str))
    variant = "unknown"
    if "regional strategist" in itext:
        variant = "current" if "Do not use AI" in itext else "older"
    return {
        "template_variant": variant,
        "ai_rule_in_instructions": "Do not use AI" in itext,
        "google_markers": wb.google_markers(),
        "properties": {k: (v if k not in ("creator", "last_modified_by") else ("present" if v else None))
                       for k, v in props.items()},
        "pivot_definitions": pivots["count"], "pivot_records": pivots["with_records"],
        "chart_objects": len(charts["charts"]), "chart_pictures": len(charts["chart_pictures"]),
        "sheets": [s["name"] + ("" if s["state"] == "visible" else f" ({s['state']})") for s in wb.sheets],
    }


def not_verified(file, pivots, q1, charts, written):
    nv = []
    if file["pivot_definitions"] and not file["pivot_records"]:
        nv.append({"check": "pivot scope (hidden-row filters)", "reason": "pivot tables have no stored data in this file"})
    if any(p.get("source_hidden_rows") for p in pivots["tables"]) and not file["pivot_records"]:
        nv.append({"check": "which rows the pivots used", "reason": "pivot source has hidden rows but no pivot data is stored"})
    if not file["pivot_definitions"]:
        nv.append({"check": "whether pivots were used", "reason": "no pivot tables in the file; they may not have been used, or were lost on export"})
    if file["chart_pictures"]:
        nv.append({"check": "series behind chart pictures", "reason": f"{file['chart_pictures']} chart(s) exist only as pictures"})
    if file["google_markers"]:
        nv.append({"check": "Excel-only behaviour", "reason": "file contains Google Sheets markers; some functions may not run in Excel"})
    if q1.get("status", "").startswith(("no Workbook", "could not")):
        nv.append({"check": "Q1 dataset", "reason": q1["status"]})
    for slot in ("Q2", "Q6"):
        objs = [c for c in charts["charts"] if c["slot"] == slot]
        pics = [p for p in charts["chart_pictures"] if p["slot"] == slot]
        empty = [c for c in objs if all(s["matches"].startswith("no values stored") for s in c["series"])]
        if not objs and pics:
            nv.append({"check": f"{slot} chart series", "reason": f"the {slot} chart exists only as a picture; read it visually or check the original file"})
        elif empty:
            nv.append({"check": f"{slot} chart series", "reason": f"{len(empty)} {slot} chart(s) point at cells with no stored values (pivot output not saved in this copy?)"})
        elif not objs and not pics:
            nv.append({"check": f"{slot} chart", "reason": f"no {slot} chart found on the answers tab (it may be elsewhere, or missing)"})
    return nv


# ----------------------------------------------------------------------------- main
def run(path, with_text=True):
    wb = Workbook(path)
    md, lk = locate_raw(wb)
    if not md or not lk:
        return {"error": "Could not find the Monthly Data and cma_lkup tables. Is this the Opensignal exercise?",
                "sheets": [s["name"] for s in wb.sheets]}
    data = Data(md, lk)
    names = Names(data)
    raw_sheets = {md["sheet"], lk["sheet"]}
    sheet, labels = answers_layout(wb)
    result = {"file": os.path.basename(path)}
    client_rows = len(data.scope())
    result["raw_data"] = {"monthly_sheet": md["sheet"], "lookup_sheet": lk["sheet"], "monthly_rows": data.md_rows,
                          "joined_rows": len(data.rows), "client_scope_rows": client_rows,
                          "matches_standard_dataset": data.md_rows == 39339 and client_rows == 2656}
    result["answers_sheet"] = sheet
    result["question_label_rows"] = labels
    result["q1"] = check_q1(wb, data, names)
    tables = check_tables(wb, data, names, sheet, labels, data_sheets=raw_sheets) if sheet else {}
    result.update(tables)
    charts = check_charts(wb, data, sheet, labels)
    result["charts"] = charts
    result.update(check_workings(wb, data))
    pivots = check_pivots(wb)
    result["pivots"] = pivots
    result["formulas"] = check_formulas(wb, pivots, raw_sheets, sheet)
    result["written_answers"] = check_written(wb, sheet, labels, with_text)
    result["file_checks"] = check_file(wb, pivots, charts)
    result["not_verified"] = not_verified(result["file_checks"], pivots, result["q1"], charts, result["written_answers"])
    return result


def summary(r):
    if "error" in r:
        return "ERROR: " + r["error"]
    L = []
    rd, q1 = r["raw_data"], r["q1"]
    L.append(f"== File: {r['file']}")
    fc = r["file_checks"]
    L.append(f"template: {fc['template_variant']} (AI rule in instructions: {fc['ai_rule_in_instructions']}) | "
             f"pivots: {fc['pivot_definitions']} (with stored data: {fc['pivot_records']}) | charts: {fc['chart_objects']} objects, "
             f"{fc['chart_pictures']} pictures | Google markers: {', '.join(fc['google_markers']) or 'none'}")
    L.append(f"raw data: {rd['monthly_rows']:,} rows in '{rd['monthly_sheet']}'; client scope recomputes to {rd['client_scope_rows']:,} rows"
             f" | standard dataset: {rd['matches_standard_dataset']}")
    L.append(f"\n== Q1 ({q1.get('sheet')}): {q1.get('status')}")
    if "visible_rows" in q1:
        L.append(f"   rows: {q1['visible_rows']:,} visible of {q1['data_rows']:,} (expected {q1['expected_rows']:,}); "
                 f"SubRegion column: {q1['subregion_present']}; regions: {q1['regions_visible']}; min population: {q1['min_population_visible']}")
    if q1.get("headers_matched_loosely"):
        L.append(f"   headers matched despite spelling: {q1['headers_matched_loosely']}")
    for i in q1.get("issues", []):
        L.append(f"   - {i}")
    ch = r.get("charts", {})
    for slot in ("Q2", "Q6"):
        cs = [c for c in ch.get("charts", []) if c["slot"] == slot]
        ps = [p for p in ch.get("chart_pictures", []) if p["slot"] == slot]
        L.append(f"\n== {slot} charts on the answers tab: {len(cs)} chart(s), {len(ps)} picture(s)")
        for c in cs:
            L.append(f"   row {c['row']} {'/'.join(c['types'])} '{c['title'] or ''}': " +
                     "; ".join(f"{s['name'] or 'series'} -> {s['matches']}" for s in c["series"]))
    L.append(f"   Q2 workings (12-month runs in Workbook 1/2): " +
             ("; ".join(f"{h['sheet']}!{h['range']} -> {h['matches']} "
                        f"({'pivot output' if h.get('inside_pivot') else str(h['formulas']) + ' formulas'})"
                        for h in r.get("q2_workings", [])) or "none found"))
    L.append(f"   Q6 workings (Workbook 6): " +
             ("; ".join(f"{h['sheet']}!{h['range']} -> {h['matches']}" for h in r.get("q6_workings", [])) or "none found"))
    if "q3" in r:
        q3 = r["q3"]
        L.append(f"\n== Q3: {q3['correct_markets']}/5 expected markets; {q3['rows_found']} rows found; "
                 f"SubRegions given: {q3['subregions_given']}; markets under 500k: {q3['small_markets_given']}")
        for it in q3["items"]:
            L.append(f"   {it.get('cma') or it.get('wrong_unit_subregion')}: value {it.get('value')} "
                     f"(expected {it.get('expected_aug')}, match {it.get('value_matches')}, in expected five {it.get('in_expected_five')})"
                     + (f" | {it['diagnosis']}" if it.get("diagnosis") else ""))
        L.append(f"   expected: " + "; ".join(f"{n} {v}%" for n, v in r["expected_q3"]))
        q4i = r["q4"]["items"]
        L.append(f"\n== Q4 (market names as written on the Answers tab): {r['q4']['rows_found']} rows; "
                 f"{sum(1 for it in q4i if it.get('in_expected_five'))}/5 are the expected markets; "
                 f"Aug values consistent with Q3: {r.get('q3_q4_aug_consistent')}")
        for it in q4i:
            L.append(f"   {it.get('cma') or it.get('wrong_unit_subregion')}: values {it.get('values')} | Jul ok {it.get('jul_matches')}, "
                     f"Aug ok {it.get('aug_matches')} | change {it.get('change_value')} -> {it.get('change_kind')} "
                     f"(expected {it.get('expected_pct_change')}%) | formula on own values: {it.get('formula_on_own_values')}"
                     + (" | July and August columns swapped on this row" if it.get("jul_aug_swapped") else "")
                     + "".join(f" | {k}: {it[k]}" for k in ("jul_diagnosis", "aug_diagnosis") if it.get(k)))
        e5 = r.get("expected_q5") or {}
        L.append(f"\n== Q5: expected {e5.get('subregion')} {e5.get('q2')}% -> {e5.get('q3')}% ({e5.get('pct_change'):+}%)" if e5 else "\n== Q5")
        for it in r["q5"]["items"]:
            L.append(f"   {it.get('subregion') or it.get('wrong_unit_cma')}: values {it.get('values')} | expected winner {it.get('is_expected')} | "
                     f"2Q ok {it.get('q2_matches')}, 3Q ok {it.get('q3_matches')}, change ok {it.get('change_matches')}, "
                     f"pp {it.get('change_is_pp')}, averaged-monthly {it.get('matches_averaged_monthly')}, "
                     f"no-population-filter {it.get('matches_no_population_filter')}")
    pv = r["pivots"]
    L.append(f"\n== Pivots: {pv['count']} (with stored data: {pv['with_records']})")
    for p in pv["tables"]:
        L.append(f"   {p['sheet']} {p['location']} <- {p.get('source_sheet') or p.get('source_name')}!{p.get('source_ref')} "
                 f"| stored data {p['has_records']} | source hidden rows {p.get('source_hidden_rows')}")
    f = r["formulas"]
    L.append(f"\n== Formulas: per sheet {f['formulas_per_sheet']}")
    L.append(f"   advanced functions {f['advanced_functions'] or 'none'} | IFERROR x{f['iferror_count']} | over 150 chars: {f['formulas_over_150_chars']}")
    for x in f["longest_formulas"][:3]:
        L.append(f"   longest: {x['sheet']}!{x['cell']} ({x['length']} chars) {x['formula'][:160]}")
    L.append(f"   typed numbers outside pivots (by tab): {f['typed_numbers_outside_pivots']}")
    w = r["written_answers"]
    L.append(f"\n== Written answers (each assigned to the nearest question prompt; read them to confirm)")
    for k in ("3a", "3b", "4a", "4b", "5a", "q6_commentary", "unassigned"):
        e = w.get(k, {})
        if k == "unassigned" and not e.get("present"):
            continue
        L.append(f"   {k}: {'present' if e.get('present') else ('placeholder left' if e.get('placeholder_left') else 'missing')}"
                 f" ({e.get('words', 0)} words{'; at ' + ', '.join(e['locations']) if e.get('locations') else ''}"
                 f"{'; ' + ', '.join(e['assigned_by']) if e.get('assigned_by') else ''})")
        if e.get("text"):
            L.append("      " + e["text"].replace("\n", "\n      "))
    L.append(f"   near-identical answers: {w.get('near_identical') or 'none'} | style counts: {w.get('style_counts')}")
    L.append("   attention-to-detail signals (mechanical only; bullets, shorthand and isolated typos are not counted):")
    for s in w.get("attention_signals") or []:
        L.append(f"      - {s['question']}: {s['signal']} ({s['location']})")
    if not w.get("attention_signals"):
        L.append("      none found mechanically")
    L.append("\n== Not verified")
    for n in r["not_verified"]:
        L.append(f"   - {n['check']}: {n['reason']}")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--json")
    ap.add_argument("--no-text", action="store_true")
    a = ap.parse_args()
    r = run(a.path, with_text=not a.no_text)
    print(summary(r))
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(r, fh, indent=1, default=str)


if __name__ == "__main__":
    sys.exit(main())
