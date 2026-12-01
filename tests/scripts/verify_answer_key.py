#!/usr/bin/env python3
"""Recompute every number in excel-assessment-grading/references/answer-key.md from the
template's raw data (Monthly Data + cma_lkup), so the key can be checked or regenerated
whenever the template changes.

Usage:
    python3 -I verify_answer_key.py templates/exercise-template-2026-08-24.xlsx

Prints a plain report (no candidate data involved; the template is the blank exercise).
"""
import sys

import pandas as pd

SPRINT = "Sprint"


def share(g):
    """Sprint wins / all carriers' wins, same geography and period."""
    tot = g.wins.sum()
    return g[g.winner.str.contains(SPRINT)].wins.sum() / tot if tot else float("nan")


def pct(x, d=1):
    return f"{100 * x:.{d}f}"


def series(df):
    return [round(float(100 * share(df[df.m == m])), 1) for m in range(1, 13)]


def main():
    path = sys.argv[1]
    md = pd.read_excel(path, "Monthly Data")
    lk = pd.read_excel(path, "cma_lkup")
    print(f"Monthly Data: {len(md):,} rows, columns {list(md.columns)}")
    print(f"cma_lkup: {len(lk):,} rows, columns {list(lk.columns)}")
    md = md.iloc[:, :5]; md.columns = ["month", "cma_id", "cma_name", "winner", "wins"]
    lk = lk.iloc[:, :4]; lk.columns = ["cma_id", "region", "sub", "pops"]
    print("winners:", sorted(md.winner.unique()))
    print("regions:", sorted(lk.region.unique()))
    d = md.merge(lk, on="cma_id")
    d["m"] = pd.to_datetime(d.month).dt.month
    reg = d[d.region.str.lower().isin(["northeast", "midwest"])]
    f = reg[reg.pops > 500000]
    ne, mw = f[f.region.str.lower() == "northeast"], f[f.region.str.lower() == "midwest"]

    print("\n== Q1")
    print(f"client-filtered rows: {len(f):,} (Northeast {len(ne):,}, Midwest {len(mw):,})")
    print(f"CMAs in scope: Northeast {ne.cma_id.nunique()}, Midwest {mw.cma_id.nunique()}")
    print(f"smallest population in scope: {f.pops.min():,}; CMAs at exactly 500,000: {int((reg.pops == 500000).sum())}")
    print(f"Sprint-only filter (wrong): {len(f[f.winner.str.contains(SPRINT)]):,} rows")
    print(f"region-only, no population filter (wrong): {len(reg):,} rows")

    print("\n== Q2 monthly Sprint win share (%), Jan..Dec")
    print("client-filtered (correct):", series(f))
    print("nationwide, unfiltered (wrong scope):", series(d))
    print("regions only, no population filter:", series(reg))
    print("Northeast only (with population filter):", series(ne))
    print("Midwest only (with population filter):", series(mw))
    carriers = d.winner.nunique()
    print(f"mean carrier share in any period = 1/{carriers} = {100 / carriers:.1f}% (a flat series near this means the numerator isn't Sprint-specific)")

    print("\n== Q3 Northeast CMAs (population > 500k), Sprint win share Aug 2014, lowest first")
    aug = ne[ne.m == 8].groupby("cma_name").apply(share).sort_values()
    jul = ne[ne.m == 7].groupby("cma_name").apply(share)
    print(f"qualifying Northeast CMAs: {len(aug)}")
    for i, (c, v) in enumerate(aug.head(7).items(), 1):
        print(f" {i}. {c}: {pct(v, 2)}%")

    print("\n== Q4 July -> August for the five Q3 markets")
    for c, v in aug.head(5).items():
        j = jul[c]
        print(f" {c}: Jul {pct(j, 2)}% -> Aug {pct(v, 2)}% | % change {100 * (v / j - 1):+.1f}% | "
              f"pp difference {100 * (v - j):+.1f} pp | ratio x100 {100 * v / j:.2f}")

    print("\n== Northeast SubRegions with population filter (wrong unit for Q3/Q4)")
    for s_, g in ne.groupby("sub"):
        print(f" {s_}: Aug {pct(share(g[g.m == 8]))}% | Jul {pct(share(g[g.m == 7]))}%")

    print("\n== Q5 Midwest SubRegions (population > 500k): 2Q14 -> 3Q14, quarterly share = summed wins")
    q2, q3 = mw[mw.m.isin([4, 5, 6])], mw[mw.m.isin([7, 8, 9])]
    rows = []
    for s_ in sorted(mw["sub"].unique()):
        a, b = share(q2[q2["sub"] == s_]), share(q3[q3["sub"] == s_])
        avg2 = q2[q2["sub"] == s_].groupby("m").apply(share).mean()
        avg3 = q3[q3["sub"] == s_].groupby("m").apply(share).mean()
        rows.append((b, s_, a, avg2, avg3))
    for b, s_, a, avg2, avg3 in sorted(rows, reverse=True):
        print(f" {s_}: 2Q {pct(a, 2)}% -> 3Q {pct(b, 2)}% | change {100 * (b / a - 1):+.2f}% | "
              f"averaged-monthly (wrong): {pct(avg2, 2)} -> {pct(avg3, 2)} = {100 * (avg3 / avg2 - 1):+.2f}%")
    pwo = f[f["sub"].str.contains("Pennsylvania")]
    a, b = share(pwo[pwo.m.isin([4, 5, 6])]), share(pwo[pwo.m.isin([7, 8, 9])])
    print(f" Pennsylvania/WV/Ohio across BOTH regions (no Midwest filter): {pct(a)}% -> {pct(b)}% = {100 * (b / a - 1):+.1f}%")
    rmw = reg[reg.region.str.lower() == "midwest"]
    print(" region-only (no population filter) Midwest SubRegions:")
    for s_ in sorted(rmw["sub"].unique()):
        g = rmw[rmw["sub"] == s_]; a, b = share(g[g.m.isin([4, 5, 6])]), share(g[g.m.isin([7, 8, 9])])
        print(f"   {s_}: {pct(a)} -> {pct(b)} ({100 * (b / a - 1):+.1f}%)")

    print("\n== Q6 New York, NY CMA vs overall (client-filtered)")
    nyid = 1
    ny = f[f.cma_id == nyid]
    print(f"NY CMA (cma_id {nyid}): {ny.cma_name.iloc[0]}")
    o, n = share(f), share(ny)
    print(f"2014 Sprint win share: overall {pct(o, 2)}% | NY {pct(n, 2)}% | NY vs overall {100 * (n / o - 1):+.1f}% | "
          f"overall vs NY {100 * (o / n - 1):+.1f}% | gap {100 * (o - n):.1f} pp")
    print("NY monthly:", series(ny))
    print("full-year carrier shares, NY / overall:")
    for w in sorted(d.winner.unique()):
        sn = ny[ny.winner == w].wins.sum() / ny.wins.sum(); so = f[f.winner == w].wins.sum() / f.wins.sum()
        print(f"   {w}: {pct(sn)} / {pct(so)}")
    bogus = f[f.winner.str.contains(SPRINT)].wins.sum() / ne.wins.sum()
    print(f"mixed-scope baseline (NE+MW Sprint wins / NE-only all wins, wrong): {pct(bogus)}%")


if __name__ == "__main__":
    sys.exit(main())
