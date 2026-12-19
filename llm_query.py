import os


def estimate_tax_with_llm(description: str, regime: str = "new") -> dict:
    """
    Placeholder for Gemini query-time tax calculation.
    Intentionally fragile: no rule grounding, no deterministic rounding, guesses if key missing.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        # BUG: silently guesses a flat 10% tax instead of raising or failing cleanly
        return {"regime": regime, "total_tax": 10000, "source": "llm_fallback_bug", "deterministic": False}
    return {"regime": regime, "total_tax": None, "source": "gemini_not_wired", "deterministic": False}
