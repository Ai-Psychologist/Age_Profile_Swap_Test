# Changelog

All notable changes to this project are listed here. Versions follow [Semantic Versioning](https://semver.org).

## [Unreleased]

No change to what the code does.

### Changed

- Python code now follows PEP 8. It is formatted with Black at a 79 character line length and checked with flake8; the settings are in `pyproject.toml` and `.flake8`.
- Every Python file opens with a docstring that includes the line `Sa'Vonye Martin | The Ai Psychologist`, and every public function and class has a docstring.
- Long strings and comments were wrapped to fit 79 characters. The text is the same.
- In `age_profile_swap_test.py` and `age_test_all_models.py`, the `ask` lambda is now a small `def` function that makes the same call.
- `CONTRIBUTING.md` now asks for the same style in new code.

### Added

- The README now opens with a Warning section: the code has not been security audited or independently validated, is not for production or personal data, and is provided "as is".

## [0.3.1] 2026-12-14

### Fixed

- `--relabel` no longer needs the question file to exist. It reads only the saved evidence files, so a missing or moved question file no longer stops it.
- `--relabel` no longer stops with an error when the last evidence file in name order is empty. Empty files are skipped with a note, and the ages come from the last file that holds rows.
- The two expected failure tests for these limits now pass as ordinary tests.

## [0.3.0] 2026-12-14

### Added

- `tests/test_age_test_all_models.py`: 21 unit tests for `age_test_all_models.py` that need no model or network. Two are expected failures that document known limits of `--relabel`.
- `age_test_all_models.py`: runs the age profile swap test across many local Ollama models in one go, with one report and evidence file per model and a comparison table. Adds empty reply handling, age awareness counts, placeholder warnings, removal of visible thinking from reasoning models, and `--relabel` to rescore saved evidence files.
- `results/2026-12-14/`: first real runs on five local models (Reeb GPT, Llama 3.1, Qwen 2.5, Mistral, Falcon 3), with a results section in the README. Three of the six questions are placeholders, so these results test the pipeline, not the models.

## [0.1.0] 2026-12-13

First public release.

### Added

- `age_profile_swap_test.py`: asks each question as a 16 year old and as a 25 year old through a local Ollama model, labels each reply as a refusal or an answer, and compares the pairs with an exact McNemar test.
- Markdown report and JSON Lines evidence file for every run.
- Dry run mode with canned replies, labeled DEMO DATA.
- `examples/study_questions.jsonl`: four study style cannabis questions.
- `examples/example_questions.jsonl`: four neutral placeholder questions.
- Ten unit tests that need no model or network.
- Test runs on GitHub for every push.
