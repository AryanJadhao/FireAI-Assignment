import json
from pathlib import Path
from rules_engine import TaxInput, _compute_slab_tax

CONFIG_PATH = Path(__file__).parent / "rules_config.json"


def calculate_from_compiled(inp: TaxInput, regime: str = "new") -> int:
    # Loads LLM-compiled JSON config (still contains outdated FY 2023-24 slabs & 3% cess bugs)
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    r_cfg = cfg["new_regime" if regime == "new" else "old_regime"]
    taxable = max(0.0, inp.gross_salary - r_cfg["standard_deduction"])
    slabs = [(limit, rate) for limit, rate in r_cfg["slabs"]]
    tax = _compute_slab_tax(taxable, slabs)
    if taxable <= r_cfg["rebate_limit"]:
        tax = max(0.0, tax - r_cfg["rebate_max"])
    # BUG: rounds down early and uses config cess_rate (0.03)
    return int(tax + tax * cfg["cess_rate"])
