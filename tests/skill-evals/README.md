# Skill test cases (local only)

Test cases for `excel-assessment-grading`, in the case-folder layout skill-creator uses (`prompt.md`, `case.yaml`, `graders/`). They live outside the skill on purpose: they point at the anonymised submissions in `tests/inputs/submissions/`, which are git-ignored, so they only run on a machine that has those files.

- **Quick run** (`quick.txt`): 6 working submissions, one per group.
- **Full run** (`full.txt`): all 13 working submissions.
- **Held-back check** (`holdout.txt`): the 6 held-back submissions, run **once**, at the end. They have only the three general statements, so the files aren't examined in advance; the main measure is `evaluate.py --set held-back --save`. Don't tune the skill on their results.

Run results go to `tests/skill-evals-workspace/` (git-ignored). Each run saves `report.md` and `result.json`. Copy each `result.json` to `tests/outputs/<id>.json` and run `tests/scripts/evaluate.py` to compare with reviewer scores.

## Keeping the answers away from the grading runs

The grading runs (with and without the skill) must never see the test statements, the reviewer verdicts or earlier results. If they could, the test would measure nothing. Two layers make sure they can't, on top of telling them not to look:

1. **Sealing** (`tests/scripts/seal_eval_answers.sh`): the statements (`*/graders/`), `tests/inputs/verdicts.csv`, `tests/outputs/` and `tests/skill-evals-workspace/` are packed into one file and encrypted. The originals are removed until the runs finish. The key is random, passed only in the environment (`SEAL_KEY`), and never written to disk, so a run can't open the sealed file even if it finds it.
2. **Isolated run folders** (`tests/scripts/prepare_isolated_runs.sh`): each run works in its own folder outside the repo. That folder holds only a copy of the skill (with-skill runs) and the one submission. Runs are never told where the repo is, so git history is out of reach in practice.

**Order for every run:**

1. Commit the test statements to git (so a lost key can't lose anything).
2. Generate a key in the session that runs the tests: `SEAL_KEY=$(openssl rand -hex 24)`. Keep it in that session only.
3. `tests/scripts/prepare_isolated_runs.sh /tmp/xrun-<random> tests/skill-evals/<quick|full>.txt <iteration>`
4. `SEAL_KEY=… tests/scripts/seal_eval_answers.sh seal`, then check with `… status`.
5. Launch the grading runs, giving each only its isolated folder paths. Tell them to work only inside that folder, and not to explore the file system.
6. When all runs are done: copy the outputs back (the command is printed by step 3), then `SEAL_KEY=… tests/scripts/seal_eval_answers.sh unseal`.
7. Only now write each case's `eval_metadata.json`, which lists the statements, then run the checking agents, `evaluate.py` and the review page.

**What remains:** a determined run could still search the whole machine. Isolation plus encryption makes that very unlikely to find anything usable, but it isn't a hard sandbox.
