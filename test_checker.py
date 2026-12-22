import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from checker import check_answer
from examples import EXAMPLES, REFERENCE_POLICY


class CheckAnswerTests(unittest.TestCase):
    def test_spicejet_examples(self):
        for example in EXAMPLES:
            with self.subTest(case=example["name"]):
                claims = check_answer(REFERENCE_POLICY, example["answer"])
                actual_verdicts = [claim["verdict"] for claim in claims]
                self.assertEqual(
                    actual_verdicts,
                    example["expected_verdicts"],
                    msg=f"Returned claims: {claims!r}",
                )

    def test_normalization_and_evidence(self):
        result = check_answer("Returns are free.", "RETURNS  are free!")[0]
        self.assertEqual(result["verdict"], "supported")
        self.assertEqual(result["evidence"], "Returns are free.")

    def test_no_approval_for_changed_facts(self):
        for claim in (
            "Returns take 3 days.", "Returns do not take 30 days.", "Free taxi."
        ):
            with self.subTest(claim=claim):
                result = check_answer("Returns take 30 days.", claim)[0]
                self.assertEqual(result["verdict"], "unsupported")

    def test_headings_and_wrapped_lines(self):
        for paragraph in REFERENCE_POLICY.strip().split("\n\n"):
            body = " ".join(paragraph.splitlines()[1:])
            first = body.split(". ")[0] + "."
            result = check_answer(REFERENCE_POLICY, first)
            self.assertEqual([r["verdict"] for r in result], ["supported"])

    def test_times_and_fragments(self):
        first = "My flight was scheduled for 11 p.m. and delayed by seven hours."
        second = "SpiceJet will reimburse me."
        results = check_answer(REFERENCE_POLICY, first + " " + second)
        self.assertEqual([r["claim"] for r in results], [first, second])
        fragment = check_answer(REFERENCE_POLICY, "and 3 a.m.")[0]
        self.assertEqual(fragment["verdict"], "unsupported")

    def test_compound_answer(self):
        answer = (
            "Delays of more than four hours qualify for meals "
            "and passengers receive cash."
        )
        results = check_answer(REFERENCE_POLICY, answer)
        self.assertEqual([r["claim"] for r in results], [answer])
        self.assertEqual([r["verdict"] for r in results], ["unsupported"])

    def test_questions_and_empty_input(self):
        self.assertEqual(
            check_answer("Free returns?", "Free returns.")[0]["verdict"],
            "unsupported",
        )
        self.assertEqual(check_answer("Free returns.", "  "), [])
        self.assertEqual(check_answer("Free returns.", "!!!"), [])

    def test_meal_boundary(self):
        claim = EXAMPLES[2]["answer"].split(". ")[0]
        for hours, expected in (
            ("4", "unsupported"), ("five", "supported"), ("9", "supported")
        ):
            with self.subTest(hours=hours):
                result = check_answer(REFERENCE_POLICY, claim.replace("five", hours))[0]
                self.assertEqual(result["verdict"], expected)
                self.assertIn("more than four hours", result["evidence"])

    def test_eligibility_and_extra_promises(self):
        meal = EXAMPLES[2]["answer"].split(". ")[0]
        refund = EXAMPLES[0]["answer"]
        for claim in (
            meal.replace("on time", "late"),
            meal + " and cash",
            meal.replace("SpiceJet", "OtherAir"),
            refund.replace("working", "incorrect"),
        ):
            with self.subTest(claim=claim):
                self.assertEqual(
                    check_answer(REFERENCE_POLICY, claim)[0]["verdict"], "unsupported"
                )

    def test_refund_boundary(self):
        for weeks, expected in (
            ("one", "unsupported"), ("2", "supported"), ("4", "supported")
        ):
            claim = EXAMPLES[0]["answer"].replace("three", weeks)
            with self.subTest(weeks=weeks):
                self.assertEqual(
                    check_answer(REFERENCE_POLICY, claim)[0]["verdict"], expected
                )

    def test_changed_policy_changes_decisions(self):
        policy = REFERENCE_POLICY.replace("more than four", "more than six")
        policy = policy.replace("at least two weeks", "at least four weeks")
        for case in (EXAMPLES[0], EXAMPLES[2]):
            self.assertEqual(
                check_answer(policy, case["answer"])[0]["verdict"], "unsupported"
            )
        policy = REFERENCE_POLICY.replace("more than four", "at least three")
        self.assertEqual(
            check_answer(policy, EXAMPLES[1]["answer"])[0]["verdict"], "supported"
        )

    def test_cli(self):
        folder = Path(__file__).resolve().parent
        command = [sys.executable, "-B", "cli.py", "--policy", "policy.txt", "--answer"]
        for answer, code in [(EXAMPLES[2]["answer"], 0), (" ", 2), ("!!!", 2)]:
            run = subprocess.run(
                command + [answer], cwd=folder, capture_output=True, text=True
            )
            self.assertEqual(run.returncode, code, run.stderr)
            if code == 0:
                self.assertIn("1. supported", run.stdout)
                self.assertIn("2. unsupported", run.stdout)

    def test_all_policy_sentences_and_order(self):
        sections = [
            " ".join(paragraph.splitlines()[1:])
            for paragraph in REFERENCE_POLICY.strip().split("\n\n")
        ]
        results = check_answer(REFERENCE_POLICY, " ".join(sections))
        self.assertEqual(len(results), 8)
        self.assertTrue(all(result["verdict"] == "supported" for result in results))
        self.assertEqual(
            [r["claim"] for r in results],
            [" ".join(r["evidence"].split()) for r in results],
        )

    def test_number_words_match_digits(self):
        result = check_answer(
            "Refunds take seven working days.", "Refunds take 7 working days."
        )[0]
        self.assertEqual(result["verdict"], "supported")

    def test_question_is_not_evidence(self):
        for reference, answer, expected in [
            ("Refunds are allowed?", "Refunds are allowed.", ["unsupported"]),
            ("Refunds are allowed.", "Refunds are allowed?", ["unsupported"]),
            ("!!!", "!!!", []),
            ("", "Refunds are allowed.", ["unsupported"]),
        ]:
            with self.subTest(reference=reference, answer=answer):
                results = check_answer(reference, answer)
                self.assertEqual([r["verdict"] for r in results], expected)

    def test_conditions_are_not_dropped(self):
        meal = EXAMPLES[2]["answer"].split(". ")[0] + "."
        for claim in (
            meal.replace("If you checked in on time and your flight", "If your flight"),
            meal.replace("checked in on time", "did not check in on time"),
            meal.replace("will provide", "will not provide"),
            meal.replace("five hours", "five minutes"),
            meal.replace("a meal", "a meal and cash"),
        ):
            with self.subTest(claim=claim):
                self.assertEqual(check_answer(REFERENCE_POLICY, claim)[0]["verdict"],
                                 "unsupported")
        for heading in ("Only members", "# Only members"):
            result = check_answer(heading + "\nReturns are free.", "Returns are free.")
            self.assertEqual(result[0]["verdict"], "unsupported")

    def test_provider_is_part_of_the_evidence(self):
        meal = EXAMPLES[2]["answer"].split(". ")[0] + "."
        policy = (
            "SpiceJet sells tickets. For passengers who checked in on time, "
            "OtherAir provides meals for delays of more than four hours."
        )
        self.assertEqual(check_answer(policy, meal)[0]["verdict"], "unsupported")
        other_policy = REFERENCE_POLICY.replace("SpiceJet", "North Air")
        for example in EXAMPLES:
            with self.subTest(case=example["name"]):
                answer = example["answer"].replace("SpiceJet", "North Air")
                results = check_answer(other_policy, answer)
                self.assertEqual(
                    [r["verdict"] for r in results], example["expected_verdicts"]
                )

    def test_threshold_rules_require_complete_policy_statements(self):
        meal = EXAMPLES[2]["answer"].split(". ")[0] + "."
        for policy in (
            REFERENCE_POLICY.replace("provides\nmeals", "does not provide\nmeals"),
            REFERENCE_POLICY.replace(
                "for delays of more than four hours.",
                "for delays of more than four hours if seats are available.",
            ),
        ):
            with self.subTest(policy=policy):
                self.assertNotEqual(policy, REFERENCE_POLICY)
                self.assertEqual(
                    check_answer(policy, meal)[0]["verdict"], "unsupported"
                )
        duplicate = REFERENCE_POLICY + (
            "\n\nFor passengers who checked in on time, SpiceJet provides meals "
            "for delays of at least eight hours."
        )
        self.assertEqual(check_answer(duplicate, meal)[0]["verdict"], "unsupported")

    def test_cli_file_errors(self):
        folder = Path(__file__).resolve().parent
        with TemporaryDirectory() as directory:
            blank = Path(directory) / "blank.txt"
            blank.write_text(" \n", encoding="utf-8")
            invalid = Path(directory) / "invalid.txt"
            invalid.write_bytes(b"\xff")
            for path in (blank, invalid, Path(directory) / "missing.txt"):
                with self.subTest(path=path.name):
                    run = subprocess.run(
                        [
                            sys.executable, "-B", "cli.py", "--policy", str(path),
                            "--answer", "A claim.",
                        ],
                        cwd=folder,
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(run.returncode, 2)
                    self.assertIn("error:", run.stderr)
                    self.assertEqual(run.stdout, "")


if __name__ == "__main__":
    unittest.main()
