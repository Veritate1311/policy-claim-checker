import unittest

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


if __name__ == "__main__":
    unittest.main()
