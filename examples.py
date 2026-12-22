from pathlib import Path


REFERENCE_SOURCE = "https://corporate.spicejet.com/PassengerRights.aspx"
REFERENCE_POLICY = Path(__file__).with_name("policy.txt").read_text(encoding="utf-8")

EXAMPLES = [
    {
        "name": "Fully supported",
        "answer": (
            "If you gave SpiceJet working contact details and it notified you of "
            "the cancellation three weeks before departure, you can choose a full refund "
            "of the amount you paid for the original booking."
        ),
        "expected_verdicts": ["supported"],
    },
    {
        "name": "Unsupported",
        "answer": (
            "If you checked in on time and your flight is delayed by three hours, "
            "SpiceJet will provide a meal."
        ),
        "expected_verdicts": ["unsupported"],
    },
    {
        "name": "Mixed",
        "answer": (
            "If you checked in on time and your flight is delayed by five hours, "
            "SpiceJet will provide a meal. SpiceJet will reimburse you for any hotel you "
            "book yourself."
        ),
        "expected_verdicts": ["supported", "unsupported"],
    },
]
