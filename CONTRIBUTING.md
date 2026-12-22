# Contributing

Thank you for looking at this. Before you spend time on a change, read this page.

## Licence first

This repository does not yet have a licence. The owner has not chosen one, so until a licence file is added, others have no clear right to reuse the work. Third party parts keep their own licences (see `THIRD_PARTY_NOTICES.md`).

**Contributions wait until a licence is chosen.** You can open an issue to discuss an idea. Please hold pull requests until then; any opened early will not be merged before a licence is added.

## Run the tests

Standard library only. Python 3.10 must work; CI runs 3.10 and 3.14 on Windows and Ubuntu.

    python -I tests/test_scripts.py
    python -I tests/test_content_rules.py
    python -I tests/test_repo_lint.py

On macOS and Linux, use `python3` instead of `python`. Run each command on its own. The tests are offline and use `tests/fixtures`.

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
