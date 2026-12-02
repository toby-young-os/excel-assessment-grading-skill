#!/usr/bin/env bash
# Seal (encrypt and remove) everything that reveals the expected answers while skill test
# runs are in progress, so the grading runs can't see it. Unseal afterwards.
#
# Sealed together into tests/.sealed/answers.tar.gz.enc (git-ignored):
#   - tests/skill-evals/*/graders/        the case-specific test statements
#   - tests/inputs/verdicts.csv           reviewer scores and comments
#   - tests/outputs/                      previous skill results
#   - tests/skill-evals-workspace/        previous runs, gradings, benchmark notes, feedback
#
# The key is passed in the environment (SEAL_KEY) and must never be written to disk;
# keep it only in the session that runs the tests. Commit the test statements to git
# BEFORE sealing, so a lost key can't lose work (everything sealed is either in git or
# reproducible).
#
# Usage:
#   SEAL_KEY=<random> tests/scripts/seal_eval_answers.sh seal
#   SEAL_KEY=<random> tests/scripts/seal_eval_answers.sh unseal
#   tests/scripts/seal_eval_answers.sh status
set -euo pipefail
cd "$(dirname "$0")/../.."
SEALED=tests/.sealed/answers.tar.gz.enc

paths() {
  ls -d tests/skill-evals/*/graders 2>/dev/null || true
  [ -e tests/inputs/verdicts.csv ] && echo tests/inputs/verdicts.csv
  [ -d tests/outputs ] && echo tests/outputs
  [ -d tests/skill-evals-workspace ] && echo tests/skill-evals-workspace
}

case "${1:-status}" in
  seal)
    : "${SEAL_KEY:?set SEAL_KEY in the environment}"
    [ -e "$SEALED" ] && { echo "already sealed: $SEALED"; exit 1; }
    mkdir -p tests/.sealed
    mapfile -t P < <(paths)
    [ ${#P[@]} -eq 0 ] && { echo "nothing to seal"; exit 1; }
    tar czf - "${P[@]}" | openssl enc -aes-256-cbc -pbkdf2 -salt -pass env:SEAL_KEY -out "$SEALED"
    # verify the archive decrypts and lists before deleting anything
    openssl enc -d -aes-256-cbc -pbkdf2 -pass env:SEAL_KEY -in "$SEALED" | tar tzf - > /dev/null
    rm -rf "${P[@]}"
    mkdir -p tests/outputs && touch tests/outputs/.gitkeep
    echo "sealed ${#P[@]} paths into $SEALED"
    ;;
  unseal)
    : "${SEAL_KEY:?set SEAL_KEY in the environment}"
    [ -e "$SEALED" ] || { echo "not sealed"; exit 1; }
    openssl enc -d -aes-256-cbc -pbkdf2 -pass env:SEAL_KEY -in "$SEALED" | tar xzf -
    rm -f "$SEALED"; rmdir tests/.sealed 2>/dev/null || true
    echo "unsealed"
    ;;
  status)
    if [ -e "$SEALED" ]; then echo "SEALED ($SEALED)"; else echo "not sealed"; fi
    echo "statement folders present: $(ls -d tests/skill-evals/*/graders 2>/dev/null | wc -l)"
    echo "verdicts.csv present: $([ -e tests/inputs/verdicts.csv ] && echo yes || echo no)"
    ;;
  *) echo "usage: $0 seal|unseal|status"; exit 2 ;;
esac
