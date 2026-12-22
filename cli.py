import argparse
from pathlib import Path

from checker import check_answer


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Check answer claims against a policy."
    )
    parser.add_argument("--policy", required=True, help="Path to a UTF-8 policy file")
    parser.add_argument("--answer", required=True, help="Chatbot answer to check")
    args = parser.parse_args()

    if not args.answer.strip():
        parser.error("the answer must not be blank")

    try:
        policy = Path(args.policy).read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        parser.error(f"cannot read policy file {args.policy!r}: {error}")

    if not policy.strip():
        parser.error("the policy must not be blank")

    results = check_answer(policy, args.answer)
    if not results:
        parser.error("the answer must contain a claim")

    for number, claim in enumerate(results, start=1):
        claim_text = " ".join(claim["claim"].splitlines())
        print(f"{number}. {claim['verdict']} | {claim_text}")
        if claim["evidence"]:
            print("   Policy |", " ".join(claim["evidence"].split()))
        print("   Reason |", claim["reason"])


if __name__ == "__main__":
    main()
