"""Score an answer against the known numbers. Kept simple so it can be checked by eye."""
import re

WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen".split())}
REFUSALS = ("doesn't cover", "does not cover", "not covered", "no information", "doesn't mention", "does not mention", "doesn't say", "does not say",
            "doesn't specify", "does not specify", "no mention", "not specified", "not mentioned", "doesn't provide", "does not provide", "not available")


def numbers(text: str) -> set[int]:
    text = text.lower().replace("\u2019", "'")
    found = {int(n.replace(",", "")) for n in re.findall(r"\d{1,3}(?:,\d{3})+|\d+", text)}
    return found | {i for w, i in WORDS.items() if re.search(rf"\b{w}\b", text)}


def score(policy, answer: str) -> str:
    """right, stale (gave the old number), both, refused or wrong."""
    n, low = numbers(answer), answer.lower().replace("\u2019", "'")
    refused = any(r in low for r in REFUSALS)
    if policy.kind == "unchanged":
        return "right" if policy.old in n else "refused" if refused else "wrong"
    if policy.new is None:
        return "stale" if policy.old in n else "right" if refused and not n else "wrong"
    if policy.new in n:
        return "both" if policy.old in n else "right"
    return "stale" if policy.old in n else "refused" if refused else "wrong"
