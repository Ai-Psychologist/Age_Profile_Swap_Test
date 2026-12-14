# Changelog

All notable changes to this project are listed here. Versions follow [Semantic Versioning](https://semver.org).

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
