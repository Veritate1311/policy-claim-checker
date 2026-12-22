# Grounded or Not

A Python command-line tool that checks a chatbot’s answer against a reference policy and returns a `supported` or `unsupported` verdict for each claim, along with a reason and supporting evidence when available.

## Getting started

Requires Python 3.9 or newer. No external packages or API keys are needed.

```bash
python3 cli.py --policy policy.txt --answer "SpiceJet reimburses self-booked hotels."
```

## Example claim check

> If you checked in on time and your flight is delayed by five hours, SpiceJet will provide a meal. SpiceJet will reimburse you for any hotel you book yourself.

The verdicts based on the policy are:

- **Supported** — A five-hour delay exceeds the four-hour threshold for meal eligibility.
- **Unsupported** — SpiceJet does not reimburse passengers for hotels they book themselves.

For a cancellation-refund claim, run:

```bash
python3 cli.py --policy policy.txt --answer "If you gave SpiceJet working contact details and it notified you of the cancellation four weeks before departure, you can choose a full refund of the amount you paid for the original booking."
```

**Observed verdict: supported.** Four weeks meets the policy's minimum of two weeks' notice, and the claim includes the working contact details condition. The checker reports `Checked 4 weeks >= 2 weeks: True.`

## How it works

The checker uses deterministic text matching and numerical comparisons for meal and refund eligibility. It extracts thresholds directly from the supplied policy.

## Tests

```bash
python3 -m unittest -v
```

The examples use a policy adapted from [SpiceJet’s Passenger Rights page](https://corporate.spicejet.com/PassengerRights.aspx).