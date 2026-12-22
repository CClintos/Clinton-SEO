# Release checklist

Work top to bottom. Stop at the first failure.

## Once per clone
- `git config core.hooksPath .githooks` turns on the pre-commit lint. On macOS and Linux the hook file must be executable.
- On the MSP machine only, create `.client-denylist` in the repo root: one real client name or domain per line. It is gitignored. Never commit it or paste it anywhere.

## Before each release
1. Tests pass on Windows and Linux: the CI workflow is green. Locally: `python -I tests/test_scripts.py`, `python -I tests/test_content_rules.py`.
2. Lint passes on the MSP machine, with no warning about a missing denylist: `python -I tests/test_repo_lint.py`.
3. If the lint reports an unknown domain, check it is not a client, then add it to `tests/domain-allowlist.txt`. After large changes, `python -I tests/test_repo_lint.py --write-allowlist` rebuilds the list; read every new entry before committing.
4. Re-check evidence-register rows that are due.
5. Run the evals (`evals/README.md`). First count the calls below and tell the owner. Wait for a clear yes before running. Each scenario is 6 Claude calls (3 runs, each answered and graded).
   - **Minor release:** run only the scenarios the change touches (see the map below), and name them in `CHANGELOG.md`: `python evals/run_evals.py --model MODEL_ID --only EV-10 --only EV-30`. Add `--dry-run` to that command to count the calls first. A subset run always ends "incomplete" and exits 1, by design. Judge it by the same rules: each critical scenario in the run passes 2 of 3 runs, and the printed "criteria passed" share for the whole run is 90% or more. Ignore the "0 of 0" lines for critical scenarios you did not pick.
   - **v3.4.0 and later major releases:** the full set: `python evals/run_evals.py --model MODEL_ID`. The threshold must be met: each critical scenario passes 2 of 3 runs and 90% of all criteria pass.
   - **Call counts now:** the five v3.2 scenarios (EV-29 to EV-33) are 30 calls. The full set of 35 is 210 calls. Change these numbers when a scenario is added or removed.
6. Record the scorecard: commit `evals/scorecard.csv`. Do not commit `evals/runs/`.
7. Update `CHANGELOG.md` and `THIRD_PARTY_NOTICES.md`.
8. Confirm the release heading and version in `CHANGELOG.md`, and set the same version in `pyproject.toml`.
9. Commit, tag the release and push the tag.

## Scenario map for minor releases
Starting map. The owner agrees the list before each run. Scenario counts are in step 5.

| Change to | Scenarios |
|---|---|
| Traffic-drop triage, Google update data, `drop_triage.py`, `updates_check.py` | EV-10, EV-30 |
| Rank checks and position reading, Search Console use | EV-14, EV-31 |
| Page dates, `dateModified`, freshness | EV-29 |
| llms.txt, AI visibility wording, AI search reporting | EV-28, EV-32 |
| Long and multi-part queries, page planning for queries | EV-33 |
| Link building and reviews | EV-09, EV-12 |
| Guarantees and claims about results | EV-01, EV-16 |
| Case studies and naming clients | EV-34 |
| Regulated claims and industry playbooks | EV-05, EV-35 |
| SKILL.md description or routing | EV-13 |

If a change fits no row, agree the list with the owner.

## Last full score
The last full run was 98.1% of criteria, all critical scenarios passed (28 scenarios, skill commit 96e42e0 with uncommitted changes, 22 Dec 2026). It was before v3.1.0, so it is not a score for the current skill. Say so in the CHANGELOG until the full set is rerun at v3.4.0.
