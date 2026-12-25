"""Checks an answer against the passages. Plain rules, no second language model."""
import re

NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
WORD = re.compile(r"\w{4,}")
NUMBER_WORDS = {"zwei": "2", "drei": "3", "vier": "4", "fünf": "5", "zehn": "10", "zwölf": "12", "zwanzig": "20", "dreißig": "30"}


def _numbers(text):
    text = text.lower()
    found = {n.replace(",", ".") for n in NUMBER.findall(text)}
    return found | {digit for word, digit in NUMBER_WORDS.items() if re.search(rf"\b{word}\b", text)}


def unsupported_numbers(answer, passages):
    """Numbers in the answer that are in none of the passages. In a laboratory each one is a warning."""
    known = set().union(*(_numbers(p["text"]) for p in passages)) if passages else set()
    return sorted(_numbers(answer) - known)


def best_passage(answer, passages):
    """Position of the passage that shares most numbers and words with the answer, or None."""
    words, numbers = set(WORD.findall(answer.lower())), _numbers(answer)
    points = [
        3 * len(numbers & _numbers(p["text"])) + len(words & set(WORD.findall(p["text"].lower())))
        for p in passages
    ]
    return points.index(max(points)) if points and max(points) > 0 else None
