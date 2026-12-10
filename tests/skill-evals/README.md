# Skill test cases (local only)

Test cases for `excel-assessment-grading`. They live outside the skill on purpose: they point at the anonymised submissions in `tests/inputs/submissions/`, which are git-ignored, so they only run on a machine that has those files.

- **`grade-sub-NNN/`**: one folder per submission, holding `prompt.md` (the reviewer's request), `case.yaml` and `graders/` (that case's own test statements).
- **`general-statements/`**: the statements checked on every case: the final JSON block, the not-verified section, no candidate identity, and (added 10 Dec with the two flags) located and quoted flag signals, no certainty about AI use, and flag levels with top lines. `{id}` is filled in per case, and `post_run.py` checks them by script.
- **Lists:**
  - `quick.txt`: 6 working submissions, one per group.
  - `full.txt`: all 14 working submissions (`sub-131` added 10 Dec).
  - `batch2.txt`: batch 2 (`sub-121` to `sub-130`, added 3 Dec). Like the held-back set, only the shared statements apply. Run once on 3 Dec (`tests/results/20261203-1028-batch2.md`).
  - `ai-use.txt`: the two flagged AI-use cases (`sub-151`, `sub-152`, added 10 Dec); tests the AI-use concern.
  - `holdout.txt`: the 6 held-back submissions. They have no statements of their own, so the files weren't examined in advance. They were run **once**, on 1 Dec (`tests/results/20261201-1251-held-back.md`). Don't tune the skill on their results, and don't rerun them as if they were unseen.

Run results go to `tests/skill-evals-workspace/iteration-<name>/` (git-ignored, because the reports quote candidates' answers). Evaluation summaries go to `tests/results/` (IDs and numbers only; committed).

## Keeping the answers away from the grading runs

The grading runs (with and without the skill) must never see the test statements, the reviewer verdicts or earlier results. If they could, the test would measure nothing. Two layers make sure they can't, on top of telling them not to look:

1. **Sealing** (`tests/scripts/seal_eval_answers.sh`): the case statements (`*/graders/`), `tests/inputs/verdicts.csv`, `tests/outputs/` and `tests/skill-evals-workspace/` are packed into one file and encrypted. The originals are removed until the runs finish. The key is random, passed only in the environment (`SEAL_KEY`), and never written to disk, so a run can't open the sealed file even if it finds it.
2. **Isolated run folders** (`tests/scripts/prepare_isolated_runs.sh`): each run works in its own folder outside the repo. That folder holds only a copy of the skill (with-skill runs) and the one submission. Runs are never told where the repo is, so git history is out of reach in practice.

What remains: a determined run could still search the whole machine. Isolation plus encryption makes that very unlikely to find anything usable, but it isn't a hard sandbox.

## Order for every run

1. Commit the test statements to git, so a lost key can't lose anything.
2. Generate a key in the session that runs the tests: `SEAL_KEY=$(openssl rand -hex 24)`. Keep it in that session only.
3. `tests/scripts/prepare_isolated_runs.sh /tmp/xrun-<random> tests/skill-evals/<quick|full>.txt <iteration> [--skill-only]`. **Routine runs use `--skill-only`** (decided 10 Dec): compare with the human reviewers and the previous skill version. Run with and without the skill only at milestones: the final check, or when the Claude model changes.
4. `SEAL_KEY=… tests/scripts/seal_eval_answers.sh seal`, then check with `… status`.
5. Launch one agent per case with the skill (plus one without, at milestones), giving each only its isolated folder. Use the prompt below. Note each agent's token count and duration from its usage line.
6. When all runs are done:
   1. copy the outputs back to `tests/skill-evals-workspace/iteration-<name>/<case>/<config>/outputs/`;
   2. delete the `/tmp` run folder (it holds candidate copies);
   3. run `SEAL_KEY=… tests/scripts/seal_eval_answers.sh unseal`.
7. `python3 -I tests/scripts/post_run.py tests/skill-evals-workspace/iteration-<name> tests/skill-evals/<list>.txt --timing timing.json --baseline-dir /tmp/baseline-outputs --must-be-empty <session outputs folder>`. The last option warns if any run wrote files outside its own folder (two runs did in batch 2). This writes each case's `eval_metadata.json`, `timing.json` and `grading.json` (the general statements are checked by script), and the normalised results.
8. Run one grader agent per run to check the case's own statements: fill in each `"passed": null` in `grading.json`, with evidence, and update its summary.
9. Run the evaluation, then build the review page:
   1. `python3 -I tests/scripts/evaluate.py --set working --save` for the skill;
   2. the same with `--outputs /tmp/baseline-outputs`, without `--save`, for the baseline;
   3. from the skill-creator folder: `python3 -m scripts.aggregate_benchmark <iteration dir> --skill-name excel-assessment-grading`;
   4. then `python3 eval-viewer/generate_review.py <iteration dir> --skill-name excel-assessment-grading --benchmark <iteration dir>/benchmark.json --static <iteration dir>/review.html`.

## Run prompt (with the skill)

The baseline prompt is the same without the `Skill:` line. Instead, it says: "You have no special skill for it; use your own judgement and tools (python3 with pandas/openpyxl is available in the bash shell)."

```
Execute this task as a reviewer's assistant would.

Your working folder is <ROOT>/<case>/with_skill (it exists in the bash shell only, so use bash commands,
not the file Read/Write tools, to read and write there). Work only inside this folder: do not list, search
or open anything outside it, apart from standard tools such as python3.

- Skill: <ROOT>/<case>/with_skill/skill. Read skill/SKILL.md first and follow it, including running its scripts (in skill/scripts/).
- Task (from the user): "Can you grade this candidate's completed Excel exercise for me? It's the Opensignal MRA
  take-home. The file is attached as input/<id>.xlsx (label the candidate as <id>). Please score each question 1-3
  like our scoring form, tell me whether you'd move them on to a phone screen, and finish with a short JSON block
  of the scores and your recommendation so I can paste it."
- Put scratch files in <ROOT>/<case>/with_skill/scratch/. Never modify the input file.
- Put any images or other files you extract in scratch/ too. Never write anywhere outside your
  working folder, including any session "outputs" folder your tools may default to.
- Save outputs to <ROOT>/<case>/with_skill/outputs/: `report.md` (your full reply to the user, exactly as you
  would send it) and `result.json` (only the final JSON block).
- When finished, reply with a 3-line summary: the scores, the recommendation, and anything that went wrong.
```
