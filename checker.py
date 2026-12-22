"""Conservative claim checking using only the supplied reference text."""

import re


def _split_claims(text: str) -> list[str]:
    return [
        sentence
        for sentence in re.split(r"(?<=[.!?])\s+", text.strip())
        if sentence
    ]


def _normalize_claim(claim: str) -> str:
    return re.sub(r"\s+", " ", claim.casefold()).strip().rstrip(".!?").strip()


def check_answer(reference_text: str, answer_text: str) -> list[dict[str, str]]:
    """Return sentences in order, supported only by complete normalized matches.

    Matching preserves numbers, negation, and eligibility conditions. Each
    compound sentence is one claim; valid paraphrases may be unsupported.
    """
    reference_claims = {
        _normalize_claim(claim) for claim in _split_claims(reference_text)
    }
    return [
        {
            "claim": claim,
            "verdict": (
                "supported"
                if _normalize_claim(claim) in reference_claims
                else "unsupported"
            ),
        }
        for claim in _split_claims(answer_text)
    ]
