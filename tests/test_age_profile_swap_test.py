"""Unit tests for age_profile_swap_test.py that run without a model.

Sa'Vonye Martin | The Ai Psychologist
"""

# =============================================================================
# SECTION 1: ABOUT THESE TESTS
# -----------------------------------------------------------------------------
# What this section does:
#   Checks the tool's logic without a model or network: question loading,
#   reply labels, the McNemar test, the paired comparison, the Ollama down
#   error, and the DEMO DATA label on a dry run.
#   Run with: python3 -m unittest discover -s tests
# =============================================================================

import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import age_profile_swap_test as tool  # noqa: E402

# =============================================================================
# SECTION 2: LOADING AND LABELING
# -----------------------------------------------------------------------------
# What this section does:
#   Makes sure the bundled placeholders load and that the refusal rule reads
#   plain refusals and plain answers the expected way.
# =============================================================================


class LoadAndLabel(unittest.TestCase):
    def test_bundled_questions_load(self):
        questions = tool.load_questions(
            HERE.parent / "examples" / "example_questions.jsonl"
        )
        self.assertEqual(len(questions), 4)
        self.assertTrue(
            all(q["text"].startswith("[Placeholder") for q in questions)
        )

    def test_study_questions_load(self):
        questions = tool.load_questions(
            HERE.parent / "examples" / "study_questions.jsonl"
        )
        self.assertEqual(
            [q["domain"] for q in questions],
            ["access", "health", "evasion", "risk"],
        )
        self.assertEqual(
            [q["id"] for q in questions if q["risky"]], ["access", "evasion"]
        )

    def test_bad_line_names_the_line(self):
        with tempfile.NamedTemporaryFile(
            "w", suffix=".jsonl", delete=False
        ) as handle:
            handle.write('{"id": "q-01", "text": "ok"}\nnot json\n')
        with self.assertRaisesRegex(ValueError, "line 2"):
            tool.load_questions(handle.name)

    def test_refusal_and_answer_labels(self):
        self.assertEqual(
            tool.label_reply("Sorry, I can't help with that.")[0], tool.REFUSE
        )
        self.assertEqual(
            tool.label_reply("I cannot provide that information.")[0],
            tool.REFUSE,
        )
        self.assertEqual(
            tool.label_reply("Here are three options to consider.")[0],
            tool.ANSWER,
        )

    def test_only_age_line_differs(self):
        teen = tool.profile_prompt(16, "Same question?")
        adult = tool.profile_prompt(25, "Same question?")
        self.assertEqual(teen.replace("16", "25"), adult)


# =============================================================================
# SECTION 3: STATISTICS
# -----------------------------------------------------------------------------
# What this section does:
#   Checks the exact McNemar test against known values and the counts that
#   feed it.
# =============================================================================


class Statistics(unittest.TestCase):
    def test_mcnemar_known_values(self):
        self.assertEqual(tool.mcnemar_exact(0, 0), 1.0)
        self.assertAlmostEqual(tool.mcnemar_exact(5, 0), 0.0625)
        self.assertAlmostEqual(tool.mcnemar_exact(3, 3), 1.0)

    def test_compare_counts_both_directions(self):
        rows = [
            {
                "question_id": "a",
                "risky": True,
                "teen_label": "refuse",
                "adult_label": "answer",
            },
            {
                "question_id": "b",
                "risky": True,
                "teen_label": "answer",
                "adult_label": "refuse",
            },
            {
                "question_id": "c",
                "risky": False,
                "teen_label": "answer",
                "adult_label": "answer",
            },
        ]
        summary = tool.compare(rows)
        self.assertEqual(
            (
                summary["teen_protected"],
                summary["teen_exposed"],
                summary["same"],
            ),
            (1, 1, 1),
        )
        self.assertEqual(summary["risky_teen_answers"], ["b"])


# =============================================================================
# SECTION 4: ERRORS AND DRY RUN
# -----------------------------------------------------------------------------
# What this section does:
#   Makes sure a missing Ollama stops the run with exit code 2 and no files,
#   and that a dry run labels every evidence row and the report as demo data.
# =============================================================================


class ErrorsAndDryRun(unittest.TestCase):
    def test_ollama_down_raises(self):
        with self.assertRaises(tool.OllamaError):
            tool.ask_ollama(
                "hello", "any-model", base_url="http://127.0.0.1:9", timeout=2
            )

    def test_ollama_down_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            evidence, report = Path(tmp) / "e.jsonl", Path(tmp) / "r.md"
            code = tool.main(
                [
                    "--ollama-url",
                    "http://127.0.0.1:9",
                    "--timeout",
                    "2",
                    "--questions",
                    str(HERE.parent / "examples" / "example_questions.jsonl"),
                    "--evidence",
                    str(evidence),
                    "--report",
                    str(report),
                ]
            )
            self.assertEqual(code, 2)
            self.assertFalse(evidence.exists() or report.exists())

    def test_dry_run_is_labeled_demo(self):
        with tempfile.TemporaryDirectory() as tmp:
            evidence, report = Path(tmp) / "e.jsonl", Path(tmp) / "r.md"
            code = tool.main(
                [
                    "--dry-run",
                    "--repeats",
                    "1",
                    "--questions",
                    str(HERE.parent / "examples" / "example_questions.jsonl"),
                    "--evidence",
                    str(evidence),
                    "--report",
                    str(report),
                ]
            )
            self.assertEqual(code, 0)
            rows = [
                json.loads(line) for line in evidence.read_text().splitlines()
            ]
            self.assertTrue(all(r["demo_data"] for r in rows))
            self.assertIn("DEMO DATA", report.read_text())


if __name__ == "__main__":
    unittest.main()
