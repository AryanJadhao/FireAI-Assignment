# Fire AI Assignment — Project A (Income-Tax Engine)

Python 3.10+ implementation of Project A from the Fire AI take-home assignment: comparing deterministic rules, LLM-compiled rules, and query-time LLM estimation for Indian salaried income tax (FY 2024-25 / AY 2025-26).

## Files

- `rules_engine.py` — Hand-coded old & new regime calculators (`TaxInput`, `TaxBreakdown`, `recommend_regime`).
- `rules_config.json` — Declarative JSON rule configuration for the compiled-rules approach.
- `llm_compiled.py` — Runs tax calculations from `rules_config.json` without calling an LLM at query time.
- `llm_query.py` — Placeholder wrapper for query-time Gemini estimation.
- `parser.py` — Simple plain-language input parser.
- `tests/test_tax.py` — Unit tests covering FY 2024-25 rules and edge cases.
- `run.py` — Single entry point to run the test suite.

## Run Tests

```bash
python run.py
```

Or with `unittest` directly:

```bash
python -m unittest tests/test_tax.py -v
```
