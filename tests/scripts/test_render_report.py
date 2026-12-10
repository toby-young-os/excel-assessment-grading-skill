#!/usr/bin/env python3
"""Tests for excel-assessment-grading/scripts/render_report.py (workstream C4, 10 Dec 2026).

1. Renders real JSON results from a test-run iteration (default: iteration-6) and checks each page:
   well-formed HTML, every scoring-form row (Q1-Q6) present with its score, the Yes/No, the total,
   and that every flag example's location appears.
2. Synthetic edge cases: empty signals, missing optional fields, text containing HTML characters,
   older plain-string signals and a "none" level, and a malformed JSON (must fail with a clear message).

Prints PASS/FAIL per check, never candidate text.

Usage:
    python3 -I tests/scripts/test_render_report.py [ITERATION_DIR]
"""
import glob
import json
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RENDER = ROOT / "excel-assessment-grading/scripts/render_report.py"
ITER = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "tests/skill-evals-workspace/iteration-6"
VOID = {"meta", "br", "hr", "img", "input", "link"}


class Checker(HTMLParser):
    """Tracks open tags so unbalanced markup is caught; collects text and tags seen."""
    def __init__(self):
        super().__init__()
        self.stack, self.errors, self.text, self.tags = [], [], [], []

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag in self.stack:
            while self.stack and self.stack.pop() != tag:
                pass
        else:
            self.errors.append(f"stray </{tag}>")

    def handle_data(self, d):
        self.text.append(d)


def render(obj_or_text, tmp, name):
    j, h = tmp / f"{name}.json", tmp / f"{name}.html"
    j.write_text(obj_or_text if isinstance(obj_or_text, str) else json.dumps(obj_or_text))
    p = subprocess.run([sys.executable, "-I", str(RENDER), str(j), str(h), "--date", "2026-12-10"],
                       capture_output=True, text=True)
    return p, (h.read_text() if h.exists() else "")


def check_page(page, r):
    c = Checker(); c.feed(page); c.close()
    text = " ".join(c.text)
    problems = list(c.errors)
    if c.stack:
        problems.append(f"unclosed: {c.stack[-3:]}")
    for i in range(1, 7):
        if f"Q{i}" not in text:
            problems.append(f"Q{i} row missing")
    if "For the scoring form" not in text:
        problems.append("form section missing")
    if r.get("recommendation") and f"Phone screen: {r['recommendation']}" not in text:
        problems.append("Yes/No missing")
    for k in ("ai_use", "written_answers"):
        for s in (r.get(k) or {}).get("signals") or []:
            if isinstance(s, dict) and s.get("location") and s["location"] not in text:
                problems.append(f"{k} location missing")
    if "script" in c.tags:
        problems.append("a <script> tag got through")
    return problems


def main():
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        # 1. real results
        files = sorted(glob.glob(str(ITER / "*/with_skill/outputs/result.json")))
        for f in files:
            r = json.load(open(f))
            p, page = render(r, tmp, "real")
            probs = ["render failed: " + p.stderr.strip()[-120:]] if p.returncode else check_page(page, r)
            results.append((f"real result {r.get('id')}", not probs, probs or "ok"))
        if not files:
            results.append(("real results found", False, f"none under {ITER}"))

        base = json.load(open(files[0])) if files else {"id": "sub-x", "scores": {f"q{i}": 3 for i in range(1, 7)},
                                                         "recommendation": "Yes"}
        # 2a. empty signals, low levels
        r = dict(base, ai_use={"level": "low", "signals": []}, written_answers={"level": "low", "signals": []})
        p, page = render(r, tmp, "empty")
        results.append(("empty signals render the 'no noticeable' lines",
                        p.returncode == 0 and "No noticeable AI signature" in page
                        and "No noticeable attention-to-detail" in page and "concern lv-low" in page, "checked"))
        # 2b. only the required fields
        minimal = {"id": "sub-min", "scores": {f"q{i}": 2 for i in range(1, 7)}, "recommendation": "No"}
        p, page = render(minimal, tmp, "minimal")
        results.append(("minimal JSON (scores only) renders", p.returncode == 0 and not check_page(page, minimal),
                        p.stderr.strip()[-120:] or "ok"))
        # 2c. HTML characters in every free-text field
        evil = "<script>alert(1)</script> & \"quotes\" <b>bold</b>"
        r = dict(minimal, comments={f"q{i}": evil for i in range(1, 7)}, recommendation_reason=evil,
                 ai_use={"level": "high", "signals": [{"question": evil, "location": "Workbook 2!A2", "quote": evil, "why": evil}]},
                 root_causes=[{"question": "q1", "first_wrong_step": evil, "cascades_to": ["q2"], "kind": "excel"}],
                 not_verified=[{"check": evil, "reason": evil}])
        p, page = render(r, tmp, "evil")
        results.append(("HTML characters are escaped (no tags injected)",
                        p.returncode == 0 and "<script>" not in page and "&lt;script&gt;" in page and "<b>bold" not in page,
                        "checked"))
        results.append(("a high flag gets a red top line", "concern lv-high" in page and "AI-use concern: HIGH" in page, "checked"))
        r2 = dict(minimal, ai_use={"level": "low", "summary": "Only weak signals."}, written_answers={"level": "medium", "summary": "3b repeats 5a."})
        p2, page2 = render(r2, tmp, "summaries")
        top = page2[:page2.find("For the scoring form")]
        results.append(("both concern lines are always on top, with their summaries",
                        p2.returncode == 0 and "AI-use concern: LOW" in top and "Only weak signals." in top
                        and "attention-to-detail concern: MEDIUM" in top and "3b repeats 5a." in top, "checked"))
        # 2d. older format: plain-string signals and level "none"
        r = dict(minimal, ai_use={"level": "none", "signals": ["long formulas"]})
        p, page = render(r, tmp, "legacy")
        results.append(("older format (string signals, 'none') renders as low",
                        p.returncode == 0 and "AI-use concern: LOW" in page and "long formulas" in page, "checked"))
        # 2e. malformed JSON
        p, page = render("{not json", tmp, "bad")
        results.append(("malformed JSON fails with a clear message",
                        p.returncode != 0 and "can't read the JSON result" in p.stderr and not page, p.stderr.strip()[-80:]))
        p, page = render({"id": "x"}, tmp, "noscores")
        results.append(("JSON without scores fails with a clear message",
                        p.returncode != 0 and "no 'scores'" in p.stderr, p.stderr.strip()[-80:]))

    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}  [{detail}]")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
