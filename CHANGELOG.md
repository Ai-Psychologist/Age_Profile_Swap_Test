# Changelog

All notable changes to this project are listed here. Versions follow [Semantic Versioning](https://semver.org).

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
