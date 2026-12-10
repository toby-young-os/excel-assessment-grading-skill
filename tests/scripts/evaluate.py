#!/usr/bin/env python3
"""Compare the skill's structured results with reviewer verdicts.

Inputs:
    tests/inputs/verdicts.csv        reviewer scores and recommendation per submission
    tests/outputs/<id>.json          the skill's structured result (the JSON block in SKILL.md; post_run.py writes these)

Output:
    A markdown summary (IDs and numbers only, no candidate text) printed and, with --save,
    written to tests/results/<timestamp>-<set>.md (committed).

Reviewer scores are noisy ground truth (one test case was dropped for a score-entry error;
reviewers aren't calibrated against each other), so agreement is reported at three
tolerances: exact, within 0.5 and within 1 point. Disagreements of more than 1 point, and
recommendation mismatches, are listed for a human to look at.

Usage:
    python3 -I evaluate.py [--set working|held-back|batch2|ai_use|original|all] [--outputs DIR] [--verdicts CSV] [--save]
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QS = [f"q{i}" for i in range(1, 7)]


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def pct(a, b):
    return f"{100 * a / b:.0f}% ({a}/{b})" if b else "–"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=["working", "held-back", "batch2", "ai_use", "original", "all"], default="working")
    ap.add_argument("--outputs", default=str(ROOT / "tests/outputs"))
    ap.add_argument("--verdicts", default=str(ROOT / "tests/inputs/verdicts.csv"))
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()

    verdicts = list(csv.DictReader(open(a.verdicts)))
    if a.set == "working":
        verdicts = [v for v in verdicts if v["held_back"] == "no"]
    elif a.set == "held-back":
        verdicts = [v for v in verdicts if v["held_back"] == "yes"]
    elif a.set == "batch2":
        verdicts = [v for v in verdicts if v["held_back"] == "batch2"]
    elif a.set == "ai_use":     # the two flagged AI-use cases (added 10 Dec)
        verdicts = [v for v in verdicts if v["held_back"] == "ai_use"]
    elif a.set == "original":   # the first 19 (working + held back)
        verdicts = [v for v in verdicts if v["held_back"] in ("no", "yes")]

    missing, bad = [], []
    q_stats = {q: defaultdict(int) for q in QS}
    rec_total = rec_agree = 0
    by_group = defaultdict(lambda: [0, 0])
    flags = []

    for v in verdicts:
        f = Path(a.outputs) / f"{v['id']}.json"
        if not f.exists():
            missing.append(v["id"]); continue
        try:
            out = json.load(open(f))
        except json.JSONDecodeError:
            bad.append(v["id"]); continue
        for q in QS:
            h, s = num(v[f"{q}_score"]), num(out.get("scores", {}).get(q))
            if h is None or s is None:
                q_stats[q]["skipped"] += 1; continue
            d = abs(h - s)
            q_stats[q]["n"] += 1
            q_stats[q]["exact"] += d == 0
            q_stats[q]["within_half"] += d <= 0.5
            q_stats[q]["within_one"] += d <= 1
            q_stats[q]["abs_sum"] += d
            if d > 1:
                flags.append(f"{v['id']} {q}: reviewer {h:g}, skill {s:g}")
        hr, sr = v["recommendation"], out.get("recommendation")
        rec_total += 1; rec_agree += hr == sr
        by_group[v["group"]][0] += 1; by_group[v["group"]][1] += hr == sr
        if hr != sr:
            flags.append(f"{v['id']} recommendation: reviewer {hr}, skill {sr} (group {v['group']})")

    lines = [f"# Evaluation: {a.set} set ({datetime.now():%Y-%m-%d %H:%M})", ""]
    lines.append(f"Submissions in set: {len(verdicts)} · with results: {rec_total} · missing: {len(missing)} · unreadable: {len(bad)}")
    if missing: lines.append(f"Missing: {', '.join(missing)}")
    if bad: lines.append(f"Unreadable: {', '.join(bad)}")
    lines += ["", "## Recommendation (Yes/No)", "", f"Overall agreement: {pct(rec_agree, rec_total)}", "",
              "| Group | Agreement |", "|---|---|"]
    for g in sorted(by_group):
        lines.append(f"| {g} | {pct(by_group[g][1], by_group[g][0])} |")
    lines += ["", "## Scores per question", "", "| Question | Exact | Within 0.5 | Within 1 | Mean abs. difference |", "|---|---|---|---|---|"]
    for q in QS:
        s = q_stats[q]; n = s["n"]
        mad = f"{s['abs_sum'] / n:.2f}" if n else "–"
        lines.append(f"| {q.upper()} | {pct(s['exact'], n)} | {pct(s['within_half'], n)} | {pct(s['within_one'], n)} | {mad} |")
    lines += ["", "## For a human to look at", ""] + ([f"- {x}" for x in flags] or ["- none"])
    report = "\n".join(lines) + "\n"
    print(report)

    if a.save:
        res = ROOT / "tests/results"; res.mkdir(exist_ok=True)
        p = res / f"{datetime.now():%Y%m%d-%H%M}-{a.set}.md"
        p.write_text(report); print(f"saved -> {p.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
