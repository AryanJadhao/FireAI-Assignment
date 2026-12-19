import re
from rules_engine import TaxInput


def parse_plain_language(text: str) -> dict:
    """
    Naive regex parser for plain-language descriptions.
    BUG: silently defaults missing fields instead of asking clarifying questions,
    and ignores Hinglish units like 'lakh' / 'k' or contradictory statements.
    """
    m = re.search(r"(\d+(?:\.\d+)?)", text.replace(",", ""))
    salary = float(m.group(1)) if m else 0.0
    # BUG: guesses 1,50,000 for 80C and metro=True even when unmentioned
    return {
        "input": TaxInput(gross_salary=salary, deduction_80c=150_000.0, is_metro=True),
        "clarifying_questions": [],
    }
