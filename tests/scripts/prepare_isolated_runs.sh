#!/usr/bin/env bash
# Build isolated working folders for skill test runs, outside the repo.
#
# Each run gets its own folder holding ONLY what it may see:
#   <root>/<case>/<config>/input/<id>.xlsx          the one submission
#   <root>/<case>/<config>/skill/                    copy of the skill (with_skill only)
#   <root>/<case>/<config>/outputs/                  where the run writes report.md and result.json
# The runs are given these paths, never the repo's location, so they can't reach the test
# statements, verdicts or git history. Afterwards,
# copy outputs back with the command printed at the end.
#
# Usage:
#   tests/scripts/prepare_isolated_runs.sh <root> <list-file> [iteration] [--skill-only]
#   e.g. tests/scripts/prepare_isolated_runs.sh /tmp/xrun-$RANDOM tests/skill-evals/full.txt 2
#
# --skill-only: prepare only the with_skill folders. Use it for routine runs (compare with the human
# reviewers and the previous skill version); keep the comparison without the skill for milestones
# (final checks, a change of Claude model). Decided 10 Dec 2026.
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
SKILL_ONLY=0
ARGS=()
for a in "$@"; do
  if [ "$a" = "--skill-only" ]; then SKILL_ONLY=1; else ARGS+=("$a"); fi
done
ROOT="${ARGS[0]:?root folder}"; LIST="${ARGS[1]:?list file}"; IT="${ARGS[2]:-1}"
CONFIGS="with_skill without_skill"; [ "$SKILL_ONLY" = 1 ] && CONFIGS="with_skill"
case "$ROOT" in "$REPO"*) echo "root must be outside the repo"; exit 1;; esac
mkdir -p "$ROOT"
for CASE in $(cat "$LIST"); do
  ID="${CASE#grade-}"
  for CFG in $CONFIGS; do
    D="$ROOT/$CASE/$CFG"; mkdir -p "$D/input" "$D/outputs"
    cp "$REPO/tests/inputs/submissions/$ID.xlsx" "$D/input/$ID.xlsx"
    if [ "$CFG" = with_skill ]; then
      cp -r "$REPO/excel-assessment-grading" "$D/skill"
      rm -rf "$D/skill/scripts/__pycache__"
    fi
  done
done
echo "prepared $(wc -l < "$LIST") cases x $(echo $CONFIGS | wc -w) config(s) ($CONFIGS) under $ROOT"
echo "copy results back afterwards with:"
echo "  for d in $ROOT/*/*/outputs; do c=\$(basename \$(dirname \$(dirname \$d))); g=\$(basename \$(dirname \$d)); mkdir -p $REPO/tests/skill-evals-workspace/iteration-$IT/\$c/\$g/outputs; cp \$d/* $REPO/tests/skill-evals-workspace/iteration-$IT/\$c/\$g/outputs/; done"
