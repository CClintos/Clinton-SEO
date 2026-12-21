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
5. Run the evals (`evals/README.md`): `python evals/run_evals.py --model MODEL_ID`. The threshold must be met: each critical scenario passes 2 of 3 runs and 90% of all criteria pass.
6. Record the scorecard: commit `evals/scorecard.csv`. Do not commit `evals/runs/`.
7. Update `CHANGELOG.md` and `THIRD_PARTY_NOTICES.md`.
8. Confirm the release heading and version in `CHANGELOG.md`.
9. Commit, tag the release and push the tag.
