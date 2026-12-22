REFERENCE_SOURCE = "https://corporate.spicejet.com/PassengerRights.aspx"

REFERENCE_POLICY = """Adapted from SpiceJet's official Passenger Rights page.

Airline cancellation and refunds
Passengers who provided working contact details and were notified of a
SpiceJet cancellation at least two weeks before departure can choose an
alternate flight or a full refund of the amount paid for the original booking.
If notice was given less than two weeks but at least 24 hours before departure,
SpiceJet offers an alternate flight or provides a full refund if no suitable
alternative is available.

Refreshments during delays
For passengers who checked in on time, delays of up to two hours qualify for
drinking water. Delays between two and four hours qualify for tea, coffee, and
light snacks or refreshments. Delays of more than four hours qualify for meals.

Hotel accommodation during delays
SpiceJet provides hotel accommodation where necessary if departure is delayed
by more than 24 hours. The same applies if the delay is more than six hours
and the flight was originally scheduled to depart between 8 p.m. and 3 a.m.
SpiceJet chooses the hotel and does not reimburse passengers for hotels they
book themselves.
"""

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
