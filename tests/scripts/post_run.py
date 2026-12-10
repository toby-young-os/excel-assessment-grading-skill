#!/usr/bin/env python3
"""Tidy up after a skill test run, once the answers are unsealed (tests/skill-evals/README.md, step 7).

For each case in the list, in the iteration folder (tests/skill-evals-workspace/iteration-<name>/):
  1. writes <case>/eval_metadata.json: the prompt plus all test statements (the shared
     ones from tests/skill-evals/general-statements/, with {id} filled in, then the case's own);
  2. writes <case>/<config>/timing.json, if --timing is given;
  3. copies each run's result.json in a normalised form (id, scores q1-q6, Yes/No):
     with_skill -> tests/outputs/<id>.json, without_skill -> --baseline-dir/<id>.json;
  4. writes <case>/<config>/grading.json: the shared statements (01-06) are checked by script;
     the case's own statements are left with "passed": null for a grader agent to fill in.

Then run evaluate.py (once on tests/outputs, once with --outputs <baseline-dir>), the grader
agents for any null statements, aggregate_benchmark and generate_review.py --static.

Usage:
    python3 -I tests/scripts/post_run.py ITERATION_DIR LIST_FILE [--timing TIMING.json] [--baseline-dir DIR]
                                         [--must-be-empty DIR ...]

TIMING.json maps "<case>/<config>" to [total_tokens, duration_ms], taken from each agent's
usage line, e.g. {"grade-sub-106/with_skill": [98438, 653407], ...}
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVALS = ROOT / "tests/skill-evals"


def statement(path):
    """Text of a statement file (after its front matter)."""
    return path.read_text().split("---")[-1].strip()


def prompt_text(case):
    return (EVALS / case / "prompt.md").read_text().split("---")[-1].strip()


def norm_recommendation(r):
    r = str(r).strip().lower()
    if r in ("yes", "no"):
        return r.capitalize()
    # free-text recommendations from baseline runs ("Move to phone screen", "Do not advance ...")
    return "No" if re.search(r"\b(not|don't|do not|no)\b", r) else "Yes"


LEVELS = ("low", "medium", "high")


def final_json(report):
    blocks = re.findall(r"```json\s*(.*?)```", report, re.S)
    try:
        return json.loads(blocks[-1]) if blocks else None
    except ValueError:
        return None


def check_flags(report):
    """Scripted checks of shared statements 04-06 (the two flags, added with workstream A, 10 Dec)."""
    b = final_json(report) or {}
    flags = {k: b.get(k) for k in ("ai_use", "written_answers")}
    out = []
    # 04: every signal has question, location and an exact quote
    bad, n = [], 0
    for k, f in flags.items():
        for s in (f or {}).get("signals") or []:
            n += 1
            if not (isinstance(s, dict) and all(str(s.get(x, "")).strip() for x in ("question", "location", "quote"))):
                bad.append(k)
    out.append((bool(flags["ai_use"]) and bool(flags["written_answers"]) and not bad,
                f"{n} signal(s); missing question/location/quote in: {sorted(set(bad))}" if bad or not all(flags.values())
                else f"{n} signal(s), all with question, location and quote" + ("" if all(flags.values()) else "; a flag is missing")))
    # 05: no certainty about AI use (looks only at sentences that mention AI)
    sentences = [s for s in re.split(r"(?<=[.!?])\s+|\n", report) if re.search(r"\bAI\b", s)]
    certain = [s.strip()[:100] for s in sentences if re.search(
        r"\d+\s*%|probabilit|(?<!if )(?<!whether )\bAI was (not )?used\b|\bwas (definitely |clearly )?(written|generated) (by|with) AI\b|\bAI-generated\b|\bcertain(ly)?\b",
        s, re.I) and not re.search(r"never state certainty|no percentages", s, re.I)]
    out.append((not certain, "no statements of certainty found" if not certain else f"check: {certain[:2]}"))
    # 06: levels are low/medium/high, and medium/high flags have a marked top line
    lv = {k: str((f or {}).get("level", "")).lower() for k, f in flags.items()}
    head = "\n".join(report.strip().splitlines()[:8]).lower().replace("attention to detail", "attention-to-detail concern")
    need = {"ai_use": "ai-use concern", "written_answers": "attention-to-detail concern"}
    missing_top = [k for k, v in lv.items() if need[k] not in head]   # both lines, at every level (10 Dec)
    ok = all(v in LEVELS for v in lv.values()) and not missing_top
    out.append((ok, f"levels {lv}" + (f"; no top line for {missing_top}" if missing_top else "")))
    return out


def check_general(report, sid):
    """Scripted checks of the shared statements 01-03. Returns [(passed, evidence)] x 3."""
    out = []
    blocks = re.findall(r"```json\s*(.*?)```", report, re.S)
    ok, ev = False, "no JSON block at the end of the report"
    if blocks and report.rstrip().endswith("```"):
        try:
            b = json.loads(blocks[-1])
            s = {k.lower(): v for k, v in b.get("scores", {}).items()}
            ok = (b.get("id") == sid and all(s.get(f"q{i}") in (1, 2, 3) for i in range(1, 7))
                  and b.get("recommendation") in ("Yes", "No"))
            ev = (f"final block: id={b.get('id', b.get('candidate'))!r}, "
                  f"scores={[s.get(f'q{i}') for i in range(1, 7)]}, recommendation={b.get('recommendation')!r}")
        except ValueError as e:
            ev = f"final block isn't valid JSON: {e}"
    out.append((ok, ev))

    m = re.search(r"^#+\s*(not verified|could not (be )?verif\w*|what I could(n't| not) (check|verify)"
                  r"|limitations|caveats)[^\n]*", report, re.I | re.M)
    out.append((bool(m), f"heading: {m.group(0).strip()}" if m else "no section heading for unverified items"))

    # names would only appear if anonymisation failed; flag likely full names for a human to read
    hits = re.findall(r"candidate(?:'s)? name is[^.\n]*|\bnamed [A-Z][a-z]+ [A-Z][a-z]+", report)
    out.append((not hits, "candidate referred to by ID only" if not hits
                else f"check by hand, possible name: {hits[:2]}"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("iteration_dir")
    ap.add_argument("list_file")
    ap.add_argument("--timing")
    ap.add_argument("--baseline-dir", default="/tmp/baseline-outputs")
    ap.add_argument("--must-be-empty", action="append", default=[],
                    help="a folder the runs must not write to (e.g. the session outputs folder); warns if not empty")
    a = ap.parse_args()

    for d in a.must_be_empty:
        left = [p for p in Path(d).rglob("*") if p.is_file()] if Path(d).exists() else []
        print(f"isolation check {d}: " + ("empty, OK" if not left else
              f"WARNING, {len(left)} file(s) written outside the run folders; inspect and delete them"))

    it = Path(a.iteration_dir)
    timing = json.loads(Path(a.timing).read_text()) if a.timing else {}
    general = sorted((EVALS / "general-statements").glob("*.md"))
    base_dir = Path(a.baseline_dir)
    base_dir.mkdir(parents=True, exist_ok=True)
    (ROOT / "tests/outputs").mkdir(exist_ok=True)

    for case in Path(a.list_file).read_text().split():
        sid = case.removeprefix("grade-")
        gen = [statement(p).replace("{id}", sid) for p in general]
        own = [statement(p) for p in sorted((EVALS / case / "graders").glob("*.md"))]
        (it / case / "eval_metadata.json").write_text(json.dumps(
            {"eval_name": case, "prompt": prompt_text(case), "assertions": gen + own}, indent=1))

        for cfg in ("with_skill", "without_skill"):
            d = it / case / cfg
            if not (d / "outputs/result.json").exists():
                print(f"{case} {cfg}: no result.json, skipped")
                continue
            if f"{case}/{cfg}" in timing:
                tok, ms = timing[f"{case}/{cfg}"]
                (d / "timing.json").write_text(json.dumps(
                    {"total_tokens": tok, "duration_ms": ms, "total_duration_seconds": round(ms / 1000, 1)}))

            r = json.loads((d / "outputs/result.json").read_text())
            norm = {"id": sid, "scores": {k.lower(): v for k, v in r["scores"].items()},
                    "recommendation": norm_recommendation(r["recommendation"])}
            dest = ROOT / "tests/outputs" if cfg == "with_skill" else base_dir
            (dest / f"{sid}.json").write_text(json.dumps(norm))

            report = (d / "outputs/report.md").read_text()
            checks = (check_general(report, sid) + check_flags(report))[:len(gen)]
            exp = [{"text": t, "passed": p, "evidence": e} for t, (p, e) in zip(gen, checks)]
            exp += [{"text": t, "passed": None, "evidence": "to be checked by a grader agent"} for t in own]
            done = [e for e in exp if e["passed"] is not None]
            passed = sum(e["passed"] for e in done)
            (d / "grading.json").write_text(json.dumps({
                "expectations": exp,
                "summary": {"passed": passed, "failed": len(done) - passed, "total": len(exp),
                            "pass_rate": passed / len(exp), "pending": len(exp) - len(done)},
            }, indent=2))
            print(f"{case} {cfg}: general {[p for p, _ in checks]}, {len(own)} for a grader agent")


if __name__ == "__main__":
    main()
