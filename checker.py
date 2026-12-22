"""Offline sentence matching with limited, explicit policy threshold rules."""

import re
from typing import Optional


NUMBER_WORDS = (
    "zero one two three four five six seven eight nine ten eleven twelve".split()
)
PROVIDER = r"(?P<provider>[a-z][a-z0-9]*(?: [a-z][a-z0-9]*)*)"
AMOUNT = r"(?P<amount>\d+)"
LIMIT = r"(?P<comparison>more than|at least) " + AMOUNT

# Full matches keep extra conditions, negation, and promises from being discarded.
THRESHOLD_RULES = (
    (
        r"if you checked in on time and your flight is delayed by "
        + AMOUNT + r" hours?, " + PROVIDER + r" will provide (?:a meal|meals)",
        r"for passengers who checked in on time, " + PROVIDER
        + r" provides meals for delays of " + LIMIT + r" hours?",
        "hours",
    ),
    (
        r"if you (?:gave|provided) " + PROVIDER
        + r" working contact details and (?:it notified you|you were notified) of "
        r"the cancellation " + AMOUNT + r" weeks? before departure, you can choose "
        r"a full refund(?: of the amount you paid for the original booking)?",
        r"passengers who provided working contact details and were notified of a "
        + PROVIDER + r" cancellation " + LIMIT
        + r" weeks? before departure can choose an alternate flight or a full refund "
        r"of the amount paid for the original booking",
        "weeks",
    ),
)


def _split_claims(text: str) -> list[str]:
    claims = []
    start = 0
    for boundary in re.finditer(r"(?<=[.!?])\s+", text):
        preceding = text[start:boundary.start()]
        following = text[boundary.end():]
        # A time abbreviation with a lowercase continuation is not a sentence end.
        if re.search(r"\b[ap]\.m\.$", preceding, re.IGNORECASE) and (
            following and following[0].islower()
        ):
            continue
        claims.append(preceding.strip())
        start = boundary.end()
    claims.append(text[start:].strip())
    return [claim for claim in claims if any(char.isalnum() for char in claim)]


def _normalize_claim(text: str) -> str:
    text = " ".join(text.casefold().split()).rstrip(".!")
    return re.sub(
        r"\b(?:" + "|".join(NUMBER_WORDS) + r")\b",
        lambda match: str(NUMBER_WORDS.index(match.group())),
        text,
    )


def _policy_sentences(text: str) -> list[str]:
    sentences = []
    for block in re.split(r"\n\s*\n", text.strip()):
        title, _, body = block.partition("\n")
        # Recognize simple section labels, but retain lines that look conditional.
        plain_title = re.fullmatch(r"[A-Z][a-z ]{1,55}", title)
        conditional_title = re.search(
            r"\b(?:if|unless|only|for|not|when|except|must)\b", title, re.IGNORECASE
        )
        if body and not conditional_title and (
            title.startswith("#")
            or (plain_title and body[0].isupper())
        ):
            block = body
        sentences.extend(
            sentence for sentence in _split_claims(block) if "?" not in sentence
        )
    return sentences


def _check_claim(
    claim: str, policy: dict[str, str]
) -> tuple[str, Optional[str], str]:
    text = _normalize_claim(claim)
    if text in policy:
        return "supported", policy[text], "Exact match after normalization."

    for answer_pattern, policy_pattern, unit in THRESHOLD_RULES:
        answer = re.fullmatch(answer_pattern, text)
        if not answer:
            continue
        matches = []
        for sentence, evidence in policy.items():
            rule = re.fullmatch(policy_pattern, sentence)
            if rule and rule["provider"] == answer["provider"]:
                matches.append((rule, evidence))
        # Multiple applicable rules require scope/conflict reasoning we do not do.
        if len(matches) != 1:
            continue
        rule, evidence = matches[0]
        actual = int(answer["amount"])
        limit = int(rule["amount"])
        strict = rule["comparison"] == "more than"
        passes = actual > limit if strict else actual >= limit
        comparison = ">" if strict else ">="
        reason = f"Checked {actual} {unit} {comparison} {limit} {unit}: {passes}."
        return ("supported" if passes else "unsupported"), evidence, reason

    return "unsupported", None, "No matching policy statement found."


def check_answer(
    reference_text: str, answer_text: str
) -> list[dict[str, Optional[str]]]:
    """Return ordered sentence claims with verdict, evidence, and reason.

    Compound sentences stay intact. Exact matching and two narrow threshold
    patterns can miss valid paraphrases; unsupported does not mean false.
    """
    policy = {
        _normalize_claim(sentence): sentence
        for sentence in _policy_sentences(reference_text)
    }
    results = []
    for claim in _split_claims(answer_text):
        verdict, evidence, reason = _check_claim(claim, policy)
        results.append({
            "claim": claim,
            "verdict": verdict,
            "evidence": evidence,
            "reason": reason,
        })
    return results
