# Contributing

Thank you for looking at this. Before you spend time on a change, read this page.

## Licence

This project uses the MIT licence (see `LICENSE`). By opening a pull request you agree that your change is released under it. Third party parts keep their own licences (see `THIRD_PARTY_NOTICES.md`).

## Run the tests

Standard library only. Python 3.10 must work; CI runs 3.10 and 3.14 on Windows and Ubuntu.

    python -I tests/test_scripts.py
    python -I tests/test_content_rules.py
    python -I tests/test_repo_lint.py

On macOS and Linux, use `python3` instead of `python`. Run each command on its own. To save time, run the first one in parts at once: `--shard 1/6` to `--shard 6/6` in six processes; together they run every test once. The tests are offline and use `tests/fixtures`.

## Rules for changes

- **No client data.** Never add client names, domains, exports, lead data, credentials or personal details. Examples use `example.com.au`.
- **Evidence labels.** Each Google or platform claim is labelled Confirmed, Evidence informed or Experimental. Only an official source can support Confirmed. Trade press alone is never Confirmed.
- **Sources you have opened.** Link the page you read and give the date you checked it. New claims also go in `sources/evidence-register.md`.
- **Credit.** If you borrow text or code, keep its licence text in `licenses/` and list it in `THIRD_PARTY_NOTICES.md`.
- **Style.** Australian English, plain words, and no em dashes.
- **Scripts.** Give each new script a usage docstring, clear exit codes and tests in the same change.
- **Tests stay green.** Add or update tests for what you change. Do not mark a test as expected to fail to hide a problem.

## Reporting security problems

Do not use issues for security problems. Follow `SECURITY.md`.
