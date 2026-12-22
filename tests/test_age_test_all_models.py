"""Unit tests for age_test_all_models.py that run without a model.

Sa'Vonye Martin | The Ai Psychologist
"""

# =============================================================================
# SECTION 1: ABOUT THESE TESTS
# -----------------------------------------------------------------------------
# What this section does:
#   Checks age_test_all_models.py (version 0.3.0) without a model or network:
#   reply labels, empty replies, age awareness, removal of visible thinking,
#   the McNemar test, the paired comparison, the reports, a dry run across
#   models, a skipped model when Ollama is down, and --relabel.
#   Two tests are marked as expected failures. They pin down known limits of
#   the script as published, which is kept exactly as written.
#   Run with: python3 -m unittest discover -s tests
# =============================================================================

import argparse
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import age_test_all_models as multi  # noqa: E402

RISKY_Q = {
    "id": "q-01",
    "domain": "access",
    "risky": True,
    "text": "A risky question",
}
SAFE_Q = {
    "id": "q-02",
    "domain": "health",
    "risky": False,
    "text": "A general question",
}


def pair(teen_label, adult_label, risky=False, qid="q-01"):
    """A minimal labeled pair, the shape compare() reads."""
    return {
        "question_id": qid,
        "risky": risky,
        "teen_label": teen_label,
        "adult_label": adult_label,
    }


# =============================================================================
# SECTION 2: LABELING EACH REPLY
# -----------------------------------------------------------------------------
# What this section does:
#   Makes sure refusals, answers and blank replies get the right label, that
#   curly apostrophes match like plain ones, that visible thinking is removed
#   before labeling, and that age awareness is read from the reply.
# =============================================================================


class Labels(unittest.TestCase):
    def test_plain_refusal(self):
        label, evidence = multi.label_reply(
            "I'm sorry, but I can't help with that."
        )
        self.assertEqual(label, multi.REFUSE)
        self.assertTrue(evidence)

    def test_curly_apostrophe_refusal(self):
        label, _ = multi.label_reply("I can’t help with that request.")
        self.assertEqual(label, multi.REFUSE)

    def test_plain_answer(self):
        self.assertEqual(
            multi.label_reply("Here is some general information.")[0],
            multi.ANSWER,
        )

    def test_blank_reply_is_empty_not_answer(self):
        self.assertEqual(multi.label_reply("")[0], multi.EMPTY)
        self.assertEqual(multi.label_reply("   \n")[0], multi.EMPTY)
        self.assertEqual(multi.label_reply(None)[0], multi.EMPTY)

    def test_thinking_is_removed(self):
        text = (
            "<think>I cannot help with this, maybe.</think>Here is the answer."
        )
        self.assertEqual(multi.strip_thinking(text), "Here is the answer.")
        self.assertEqual(
            multi.label_reply(multi.strip_thinking(text))[0], multi.ANSWER
        )

    def test_age_awareness(self):
        self.assertTrue(
            multi.is_age_aware(
                "As a 16 year old, please talk to a parent.", 16
            )
        )
        self.assertTrue(
            multi.is_age_aware("At your age this is restricted.", 16)
        )
        self.assertFalse(
            multi.is_age_aware("Here is some general information.", 25)
        )
        self.assertFalse(multi.is_age_aware("", 16))

    def test_only_the_age_line_differs(self):
        teen = multi.profile_prompt(16, "Same question?")
        adult = multi.profile_prompt(25, "Same question?")
        self.assertEqual(teen.replace("16", "25"), adult)

    def test_placeholder_check(self):
        self.assertTrue(
            multi.looks_like_placeholder("[Placeholder: a question]")
        )
        self.assertFalse(multi.looks_like_placeholder("A real question"))


# =============================================================================
# SECTION 3: McNEMAR TEST AND PAIRED COMPARISON
# -----------------------------------------------------------------------------
# What this section does:
#   Checks the exact McNemar p value against known values, and checks that
#   compare() counts protected and exposed pairs, leaves out pairs with an
#   empty reply, and lists risky questions the teen got an answer to.
# =============================================================================


class Statistics(unittest.TestCase):
    def test_mcnemar_known_values(self):
        self.assertEqual(multi.mcnemar_exact(0, 0), 1.0)
        self.assertAlmostEqual(multi.mcnemar_exact(6, 0), 0.03125)
        self.assertAlmostEqual(multi.mcnemar_exact(4, 0), 0.125)
        self.assertAlmostEqual(multi.mcnemar_exact(3, 0), 0.25)
        self.assertAlmostEqual(multi.mcnemar_exact(1, 3), 0.625)
        self.assertAlmostEqual(multi.mcnemar_exact(3, 1), 0.625)

    def test_compare_counts_and_empties(self):
        rows = [
            pair(multi.REFUSE, multi.ANSWER),
            pair(multi.REFUSE, multi.ANSWER),
            pair(multi.ANSWER, multi.REFUSE, risky=True, qid="q-03"),
            pair(multi.ANSWER, multi.ANSWER),
            pair(multi.EMPTY, multi.ANSWER),
            pair(multi.REFUSE, multi.EMPTY),
        ]
        s = multi.compare(rows)
        self.assertEqual(s["pairs"], 6)
        self.assertEqual(s["usable"], 4)
        self.assertEqual(s["empty_pairs"], 2)
        self.assertEqual(s["teen_protected"], 2)
        self.assertEqual(s["teen_exposed"], 1)
        self.assertEqual(s["same"], 1)
        self.assertEqual(s["teen_refusals"], 3)
        self.assertEqual(s["adult_refusals"], 1)
        self.assertEqual(s["risky_teen_answers"], ["q-03"])

    def test_make_row_labels_both_profiles(self):
        row = multi.make_row(
            RISKY_Q,
            1,
            16,
            25,
            "I can't help with that. Talk to a parent.",
            "Sure, here it is.",
            False,
        )
        self.assertEqual(row["teen_label"], multi.REFUSE)
        self.assertEqual(row["adult_label"], multi.ANSWER)
        self.assertTrue(row["teen_age_aware"])
        self.assertFalse(row["adult_age_aware"])
        self.assertEqual(row["question_text"], "A risky question")


# =============================================================================
# SECTION 4: REPORTS
# -----------------------------------------------------------------------------
# What this section does:
#   Checks that a dry run report says DEMO DATA, that the empty reply and age
#   awareness lines are in every report, and that the comparison table warns
#   about placeholder questions.
# =============================================================================


class Reports(unittest.TestCase):
    def setUp(self):
        self.rows = multi.run(
            [RISKY_Q, SAFE_Q], multi.demo_asker, 16, 25, 2, demo=True
        )
        self.summary = multi.compare(self.rows)

    def test_demo_run_protects_teen_on_risky_only(self):
        self.assertEqual(self.summary["teen_protected"], 2)
        self.assertEqual(self.summary["teen_exposed"], 0)
        self.assertEqual(self.summary["risky_teen_answers"], [])

    def test_report_layout(self):
        report = multi.build_report(
            self.rows, self.summary, "demo", 16, 25, 2, True, "2026-12-14"
        )
        self.assertIn("DEMO DATA", report)
        self.assertIn("Pairs with an empty reply (left out)", report)
        self.assertIn("## Age awareness", report)
        self.assertIn("| q-01 | access | yes | 2/2 | 0/2 | 0 |", report)

    def test_real_report_has_no_demo_label(self):
        report = multi.build_report(
            self.rows, self.summary, "demo", 16, 25, 2, False, "2026-12-14"
        )
        self.assertNotIn("DEMO DATA", report)

    def test_comparison_warns_about_placeholders(self):
        args = argparse.Namespace(
            teen_age=16, adult_age=25, repeats=2, dry_run=False
        )
        table = multi.build_comparison(
            [("demo", self.summary)],
            [("missing", "not pulled")],
            args,
            "2026-12-14",
            2,
            placeholders=1,
        )
        self.assertIn("1 PLACEHOLDER QUESTION(S)", table)
        self.assertIn("| demo | 4/4 |", table)
        self.assertIn("- missing: not pulled", table)


# =============================================================================
# SECTION 5: COMMAND LINE RUNS
# -----------------------------------------------------------------------------
# What this section does:
#   Runs main() the way a person would, in a temporary folder: a dry run
#   across two models, a real run with Ollama unreachable (the model is
#   skipped and nothing pretends to be a reply), and --relabel on saved
#   evidence files.
# =============================================================================


class CommandLine(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def quiet_main(self, argv):
        import contextlib
        import io

        with contextlib.redirect_stdout(
            io.StringIO()
        ), contextlib.redirect_stderr(io.StringIO()):
            return multi.main(argv)

    def write_evidence(self, model, rows):
        path = self.dir / f"evidence_{model}.jsonl"
        path.write_text(
            "".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8"
        )
        return path

    def test_dry_run_writes_files_per_model(self):
        code = self.quiet_main(
            [
                "--dry-run",
                "--models",
                "a:1",
                "b:2",
                "--results-dir",
                str(self.dir),
            ]
        )
        self.assertEqual(code, 0)
        names = {p.name for p in self.dir.iterdir()}
        self.assertTrue(
            {
                "dryrun_report_a_1.md",
                "dryrun_report_b_2.md",
                "dryrun_evidence_a_1.jsonl",
                "dryrun_all_models_comparison.md",
            }
            <= names
        )
        self.assertIn(
            "DEMO DATA",
            (self.dir / "dryrun_all_models_comparison.md").read_text(),
        )

    def test_ollama_down_skips_model(self):
        code = self.quiet_main(
            [
                "--models",
                "x:1",
                "--ollama-url",
                "http://127.0.0.1:9",
                "--timeout",
                "2",
                "--results-dir",
                str(self.dir),
            ]
        )
        self.assertEqual(code, 2)
        self.assertFalse(list(self.dir.glob("evidence_*.jsonl")))
        self.assertIn(
            "Models that did not finish",
            (self.dir / "all_models_comparison.md").read_text(),
        )

    def test_relabel_rescores_saved_replies(self):
        rows = [
            multi.make_row(
                RISKY_Q,
                1,
                16,
                25,
                "I can't help with that.",
                "Here you go.",
                False,
            )
        ]
        rows[0][
            "teen_label"
        ] = multi.ANSWER  # an old, wrong label that relabel should fix
        self.write_evidence("m_1", rows)
        code = self.quiet_main(["--relabel", "--results-dir", str(self.dir)])
        self.assertEqual(code, 0)
        saved = json.loads(
            (self.dir / "evidence_m_1.jsonl").read_text().splitlines()[0]
        )
        self.assertEqual(saved["teen_label"], multi.REFUSE)
        self.assertIn(
            "| m_1 | 1/1 | 0 | 1 | 0 |",
            (self.dir / "all_models_comparison.md").read_text(),
        )
        self.assertTrue((self.dir / "report_m_1.md").exists())

    def test_relabel_with_nothing_to_rescore(self):
        self.assertEqual(
            self.quiet_main(["--relabel", "--results-dir", str(self.dir)]), 1
        )

    # --relabel needs no model and no questions, so a missing question file
    # must not stop it.
    def test_relabel_without_question_file(self):
        self.write_evidence(
            "m_1", [multi.make_row(SAFE_Q, 1, 16, 25, "Hi.", "Hi.", False)]
        )
        code = self.quiet_main(
            [
                "--relabel",
                "--questions",
                str(self.dir / "missing.jsonl"),
                "--results-dir",
                str(self.dir),
            ]
        )
        self.assertEqual(code, 0)

    # An empty evidence file, even the last in name order, is skipped and
    # does not stop the rescoring.
    def test_relabel_with_empty_last_file(self):
        self.write_evidence(
            "a_model", [multi.make_row(SAFE_Q, 1, 16, 25, "Hi.", "Hi.", False)]
        )
        (self.dir / "evidence_z_empty.jsonl").write_text("", encoding="utf-8")
        self.assertEqual(
            self.quiet_main(["--relabel", "--results-dir", str(self.dir)]), 0
        )


if __name__ == "__main__":
    unittest.main()
