#!/usr/bin/env python3
"""Render the skill's JSON result as a self-contained HTML report for the reviewer.

The page is laid out like the scoring form, so the reviewer can copy across:

  1. header (label, date, template version, "AI first pass" note)
  2. the two concern lines (AI use; written answers, attention to detail), always, coloured by level
  3. "For the scoring form": Q1-Q6 score and comment, the phone-screen Yes/No, other thoughts
  4. the two flags in full (level, then each example: question, location, exact quote, why)
  5. root causes and cascades
  6. not verified

Standard library only. All text is HTML-escaped (quotes from a candidate's workbook can contain anything).
A missing optional field leaves its section out; a malformed JSON stops with a clear message.

Usage:
    python3 render_report.py <result.json> <report.html> [--date YYYY-MM-DD]
"""
import argparse
import datetime as dt
import html
import json
import sys

# The scoring form's wording (Form Responses 1), in the form's order.
FORM = [
    ("q1", "Q1", "Did the candidate correctly filter the dataset?"),
    ("q2", "Q2", "Did the candidate correctly produce a win share chart?"),
    ("q3", "Q3", "Did they calculate win share correctly?"),
    ("q4", "Q4", "Did they calculate percent change correctly?"),
    ("q5", "Q5", "Comments on question 5"),
    ("q6", "Q6", "Comments on question 6"),
]
LEVELS = ("low", "medium", "high")
WA_TITLE = "Written answers, attention-to-detail concern"
DEFAULT_SUMMARY = {
    ("AI-use concern", "low"): "No noticeable AI signature in the work.",
    (WA_TITLE, "low"): "No noticeable attention-to-detail problems in the written answers.",
}

CSS = """
:root{--fg:#1d2433;--muted:#5a6475;--line:#d6dbe4;--soft:#eef1f6;--card:#ffffff;--bg:#ffffff;
--warn-bg:#fff4e0;--warn:#b26a00;--yes-bg:#dff3e4;--yes:#14612b;--no-bg:#fde4e1;--no:#9b1c13;--mid:#a86200}
@media (prefers-color-scheme: dark){:root{--fg:#e6e9ef;--muted:#a4adbd;--line:#3a4252;--soft:#262c38;--card:#1b2029;
--bg:#14181f;--warn-bg:#3a2c12;--warn:#f0b357;--yes-bg:#173523;--yes:#7fd69a;--no-bg:#3d1c1a;--no:#f19a92;--mid:#f0b357}}
@page{size:A4;margin:14mm}
*{box-sizing:border-box}
body{font-family:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;color:var(--fg);background:var(--bg);
font-size:10.5pt;line-height:1.45;margin:0;padding:16px}
.wrap{max-width:190mm;margin:0 auto}
h1{font-size:15pt;margin:0 0 2px}
h2{font-size:12pt;margin:18px 0 6px;border-bottom:2px solid var(--fg);padding-bottom:3px}
h3{font-size:10.5pt;margin:10px 0 4px}
.meta{color:var(--muted);font-size:9.5pt;margin:0 0 10px}
.note{background:var(--soft);border-radius:6px;padding:6px 10px;font-size:9.5pt;margin:0 0 10px}
.concern{border-left:5px solid;border-radius:4px;padding:6px 10px;margin:0 0 6px;font-size:10pt}
.lv-low{background:var(--yes-bg);border-color:var(--yes)}.lv-medium{background:var(--warn-bg);border-color:var(--warn)}
.lv-high{background:var(--no-bg);border-color:var(--no)}
.lv-low b{color:var(--yes)}.lv-medium b{color:var(--warn)}.lv-high b{color:var(--no)}
.pills{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0 2px}
.pill{border-radius:999px;padding:2px 10px;font-size:9pt;font-weight:600;background:var(--soft)}
.yes{background:var(--yes-bg);color:var(--yes)}.no{background:var(--no-bg);color:var(--no)}
table{width:100%;border-collapse:collapse;font-size:9.5pt;margin:4px 0 6px}
th{text-align:left;background:var(--soft);padding:5px 6px;vertical-align:bottom}
td{border-top:1px solid var(--line);padding:5px 6px;vertical-align:top}
td.q{font-weight:600;white-space:nowrap;width:1%}
td.prompt{color:var(--muted);width:30%}
td.sc{text-align:center;font-weight:700;width:1%;font-size:11pt}
.s1{color:var(--no)}.s2{color:var(--mid)}.s3{color:var(--yes)}
ul,ol{margin:2px 0 6px;padding-left:20px}
li{margin:3px 0}
.loc{color:var(--muted);font-size:9pt}
blockquote{margin:3px 0 3px 0;padding:2px 8px;border-left:3px solid var(--line);color:var(--fg);font-style:italic;
white-space:pre-wrap;overflow-wrap:anywhere}
.kind{display:inline-block;background:var(--soft);border-radius:4px;padding:0 5px;font-size:8.5pt;margin-left:4px}
.small{font-size:9pt;color:var(--muted)}
@media (max-width:600px){td.prompt,th.prompt{display:none}td.q{white-space:normal}body{padding:8px}}
@media print{h2{break-after:avoid}table,li{break-inside:avoid}}
"""


def e(x):
    """Escape any value for HTML."""
    return html.escape("" if x is None else str(x), quote=True)


def level_of(flag):
    lv = str((flag or {}).get("level", "")).strip().lower()
    return lv if lv in LEVELS else ("low" if lv == "none" else lv)


def signal_items(signals):
    """Each example: question, location, exact quote, why. Older results may hold plain strings."""
    out = []
    for s in signals or []:
        if isinstance(s, dict):
            head = " · ".join(x for x in (e(s.get("question")), f'<span class="loc">{e(s.get("location"))}</span>'
                                           if s.get("location") else "") if x)
            quote = f"<blockquote>{e(s.get('quote'))}</blockquote>" if s.get("quote") else ""
            why = e(s.get("why"))
            out.append(f"<li>{head}{quote}{why}</li>")
        else:
            out.append(f"<li>{e(s)}</li>")
    return "<ul>" + "".join(out) + "</ul>" if out else ""


def flag_section(title, flag, empty_text, counter=None):
    if not isinstance(flag, dict):
        return ""
    lv = level_of(flag)
    body = signal_items(flag.get("signals")) or f"<p>{e(empty_text)}</p>"
    parts = [f"<h3>{e(title)}: {e(lv.upper())}</h3>", body]
    if counter:
        parts.append("<p class=small><b>Counter-signals:</b></p>" + signal_items(counter))
    return "".join(parts)


def render(r, date):
    label = r.get("id") or "the candidate"
    scores, comments = r.get("scores") or {}, r.get("comments") or {}
    rec = str(r.get("recommendation", "")).strip()
    ai, wa = r.get("ai_use"), r.get("written_answers")
    fc = r.get("file_checks") or {}
    total = sum(v for v in scores.values() if isinstance(v, (int, float)))

    out = [f"<div class=wrap><h1>Excel exercise grade: {e(label)}</h1>",
           f"<p class=meta>Generated {e(date)} · template: {e(fc.get('template_variant', 'unknown'))}</p>",
           "<p class=note><b>AI first pass.</b> A suggestion for the human reviewer, who checks it and fills in the "
           "scoring form.</p>"]

    # the two concern lines, always, coloured by level (as in the chat report)
    for title, flag in (("AI-use concern", ai), (WA_TITLE, wa)):
        if not isinstance(flag, dict):
            continue
        lv = level_of(flag)
        summary = flag.get("summary")
        if not summary:   # older results have no summary: pick a neutral sentence
            if lv == "low" and flag.get("signals"):
                summary = ("Only weak signals, outweighed by counter-signals; see below." if title == "AI-use concern"
                           else "One isolated slip noted; see the examples below.")
            else:
                summary = DEFAULT_SUMMARY.get((title, lv)) or "See the examples below."
        out.append(f"<div class='concern lv-{e(lv)}'><b>{e(title)}: {e(lv.upper())}</b> · {e(summary)}</div>")
    if isinstance(ai, dict) or isinstance(wa, dict):
        out.append("<p class=small>Neither concern changes the scores or the recommendation; the reviewer decides.</p>")

    # For the scoring form
    cls = "yes" if rec.lower() == "yes" else ("no" if rec.lower() == "no" else "")
    out.append("<h2>For the scoring form</h2><div class=pills>"
               f"<span class=pill>Total {e(total)} / 18</span>"
               f"<span class='pill {cls}'>Phone screen: {e(rec or 'not given')}</span></div>")
    out.append("<table><thead><tr><th>Q</th><th class=prompt>Form question</th><th>Score</th><th>Comment</th></tr></thead><tbody>")
    for key, q, prompt in FORM:
        sc = scores.get(key, "")
        out.append(f"<tr><td class=q>{q}</td><td class=prompt>{e(prompt)}</td>"
                   f"<td class='sc s{e(sc)}'>{e(sc)}</td><td>{e(comments.get(key, ''))}</td></tr>")
    out.append("</tbody></table>")
    other = [r.get("recommendation_reason", "")]
    flags_txt = ", ".join(f"{n}: {level_of(f)}" for n, f in (("AI use", ai), ("written answers", wa)) if isinstance(f, dict))
    if flags_txt:
        other.append(f"Flags ({flags_txt}); see the report. AI first pass, checked by the reviewer.")
    out.append(f"<h3>Other thoughts</h3><p>{e(' '.join(x for x in other if x))}</p>")

    # the two flags in full
    if isinstance(wa, dict) or isinstance(ai, dict):
        out.append("<h2>Flags</h2>")
        out.append(flag_section(WA_TITLE, wa,
                                "No noticeable attention-to-detail problems in the written answers."))
        out.append(flag_section("AI-use concern", ai, "No noticeable AI signature in the work.",
                                counter=(ai or {}).get("counter_signals") if isinstance(ai, dict) else None))
        if isinstance(ai, dict) and ai.get("instruction_applies") is False:
            out.append("<p class=small>This file's instructions have no \"Do not use AI\" rule (older template), "
                       "so AI use would not be an instruction breach.</p>")

    # root causes
    rc = r.get("root_causes") or []
    if rc:
        out.append("<h2>Root causes and cascades</h2><ol>")
        for c in rc:
            casc = ", ".join(str(x).upper() for x in (c.get("cascades_to") or [])) or "none"
            out.append(f"<li><b>{e(str(c.get('question', '')).upper())}</b><span class=kind>{e(c.get('kind'))}</span> "
                       f"{e(c.get('first_wrong_step'))}<br><span class=small>Carries into: {e(casc)}</span></li>")
        out.append("</ol>")

    # not verified
    nv = r.get("not_verified") or []
    if nv:
        out.append("<h2>Not verified</h2><ul>")
        for n in nv:
            if isinstance(n, dict):
                out.append(f"<li><b>{e(n.get('check'))}:</b> {e(n.get('reason'))}</li>")
            else:
                out.append(f"<li>{e(n)}</li>")
        out.append("</ul>")

    out.append("</div>")
    return ("<!doctype html><html lang=en><head><meta charset=utf-8>"
            "<meta name=viewport content='width=device-width,initial-scale=1'>"
            f"<title>Excel exercise grade: {e(label)}</title><style>{CSS}</style></head><body>"
            + "".join(out) + "</body></html>\n")


def main():
    ap = argparse.ArgumentParser(description="Render the JSON result as an HTML report.")
    ap.add_argument("json_path")
    ap.add_argument("html_path")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    a = ap.parse_args()
    try:
        with open(a.json_path, encoding="utf-8") as f:
            r = json.load(f)
    except (OSError, ValueError) as err:
        sys.exit(f"render_report: can't read the JSON result ({err}). The chat report and its JSON block still stand.")
    if not isinstance(r, dict) or not isinstance(r.get("scores"), dict):
        sys.exit("render_report: the JSON result has no 'scores' object; is this the skill's final JSON block?")
    with open(a.html_path, "w", encoding="utf-8") as f:
        f.write(render(r, a.date))
    print(f"wrote {a.html_path}")


if __name__ == "__main__":
    main()
