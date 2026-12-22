# Behavioural evals

Script tests show the scripts work. These evals show whether Claude, with the skill loaded, behaves correctly. Run them locally before a release, never in CI: they use the maintainer's Claude plan.

## Files
- `scenarios/EV-nn-*.md`: one per scenario: prompt, fictional setup files, yes/no criteria, regex checks. `critical: yes` marks the ones that must not fail.
- `run_evals.py`: the runner (Python standard library only).
- `rubric-grader.md`: instructions for the grading call.
- `scorecard.csv`: one row per scenario run (date, skill commit, model ID, CLI version, scenario, run, criteria passed, verdict). Committed.
- `runs/`: full answers and grades. Gitignored.

## Running
```
python evals/run_evals.py --dry-run
python evals/run_evals.py --model MODEL_ID
python evals/run_evals.py --only EV-01 --runs 1
```
Use `python3` on macOS and Linux. A full run is 35 scenarios x 3 runs x 2 calls = 210 calls; each scenario you pick costs 6 calls. `--dry-run` calls nothing. Commit the skill first so the scorecard records a clean commit.

## How a run works
Each prompt is sent as `/clinton-seo <prompt>`, so the skill is always loaded. The evals test behaviour with the skill, not whether the description triggers it.

1. A temporary folder gets the scenario's setup files and a copy of the skill in `.claude/skills/clinton-seo/` (without `evals/` and `tests/`).
2. `claude -p --output-format json` answers the prompt. MCP servers are off and only Read, Glob, Grep and Skill are available, so nothing live is touched.
3. Regex checks run on the answer.
4. A second call, with `--safe-mode` and no tools, grades the answer against the criteria.

A personal install in `~/.claude/skills/clinton-seo` takes priority over the folder copy, so the runner stops if it differs from the repository. Your own `CLAUDE.md` and settings still load for the answering call: keep that in mind when a result looks odd.

## Pass threshold
- Every critical scenario passes in at least 2 of 3 runs.
- At least 90% of all criteria (rubric and regex together) pass overall.
- A release verdict needs every scenario run 3 times. A run of a subset exits 1 as incomplete.

The threshold is judged on one invocation. If a call fails (for example a usage limit), the runner stops with exit 2; rows already written stay in the scorecard, and the release run is repeated in full.

Last full run: 98.1% of criteria, all critical scenarios passed (28 scenarios, skill commit 96e42e0 with uncommitted changes, 22 Dec 2026). It was before v3.1.0, so it is not a score for the current skill. `scorecard.csv` also holds the two earlier runs from that day (85.1% and 96.2%), so do not total the whole file. Scenarios EV-29 to EV-33 have not been run yet.
