# Grounded or not

I built a Python command-line tool that checks a customer-service chatbot’s answer against a policy. It treats each sentence as a claim and prints a `supported` or `unsupported` verdict for each one.

The checker compares the wording of each claim with the policy after ignoring differences in capitalization, spacing, and punctuation at the end. It can miss valid claims that use different words or require comparing numbers.

## Getting started

Use Python 3.9 or newer. No packages or API keys are required.

From the project folder, copy the text inside `REFERENCE_POLICY` in `examples.py` into a plain-text file named `policy.txt`. Then run:

```sh
python3 cli.py --policy policy.txt --answer "SpiceJet reimburses self-booked hotels."
```

```text
1. unsupported | SpiceJet reimburses self-booked hotels.
```

## Example claim check

> My flight was scheduled for 11 p.m. and delayed by seven hours, so SpiceJet will provide hotel accommodation if needed. If I book my own hotel, SpiceJet will reimburse me.

The expected verdicts based on the policy are:

- Supported; The flight was scheduled during the overnight window, and the delay exceeded six hours. Hotel accommodation is provided where necessary.
- Unsupported; SpiceJet does not reimburse passengers for hotels they book themselves.

This example illustrates what the checker should pick up. It is separate from the three automated tests below.

## Tests

```sh
python3 -m unittest -v test_checker
```

One of the three test cases passed.

- Refund claim — failed; The checker missed that three weeks meets the two-week notice requirement.
- Meal claim — passed; The checker correctly flagged the promise of a meal for a three-hour delay.
- Mixed meal and hotel claim — failed; The checker correctly flagged the hotel reimbursement claim but missed that a five-hour delay qualifies for a meal when the passenger checked in on time.

The examples use a policy adapted from [SpiceJet’s Passenger Rights page](https://corporate.spicejet.com/PassengerRights.aspx).