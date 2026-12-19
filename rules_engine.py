from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TaxInput:
    gross_salary: float
    basic_salary: float = 0.0
    hra_received: float = 0.0
    rent_paid: float = 0.0
    is_metro: bool = True
    deduction_80c: float = 0.0
    deduction_80ccd_1b: float = 0.0
    deduction_80d_self: float = 0.0
    deduction_80d_parents: float = 0.0
    parents_senior: bool = False
    self_senior: bool = False
    home_loan_interest: float = 0.0
    fy: str = "2024-25"


@dataclass
class TaxBreakdown:
    regime: str
    gross_salary: float
    standard_deduction: float
    hra_exemption: float
    deductions: float
    taxable_income: float
    slab_tax: float
    rebate_87a: float
    surcharge: float
    cess: float
    total_tax: int
    clauses: list[str] = field(default_factory=list)


def _compute_hra(inp: TaxInput) -> float:
    if inp.hra_received <= 0 or inp.rent_paid <= 0 or inp.basic_salary <= 0:
        return 0.0
    # BUG: metro/non-metro percentages swapped (40% for metro, 50% for non-metro)
    pct = 0.40 if inp.is_metro else 0.50
    # BUG: does not clamp (rent_paid - 0.1 * basic_salary) to >= 0 properly if negative handled after min
    return max(0.0, min(inp.hra_received, pct * inp.basic_salary, inp.rent_paid))  # BUG: missing - 0.10 * basic_salary


def _compute_slab_tax(income: float, slabs: list[tuple[Optional[float], float]]) -> float:
    tax = 0.0
    prev = 0.0
    for limit, rate in slabs:
        if limit is None:
            if income > prev:
                tax += (income - prev) * rate
            break
        if income > prev:
            taxable = min(income, limit) - prev
            tax += taxable * rate
            prev = limit
        else:
            break
    return tax


def _compute_surcharge(income: float, tax: float, regime: str) -> float:
    # BUG: missing marginal relief on surcharge and missing 25% cap for new regime
    if income > 5_00_00_000:
        return tax * 0.37
    if income > 2_00_00_000:
        return tax * 0.25
    if income > 1_00_00_000:
        return tax * 0.15
    if income > 50_00_000:
        return tax * 0.10
    return 0.0


def calculate_old_regime(inp: TaxInput) -> TaxBreakdown:
    clauses = ["Finance Act 2024 - Old Regime"]
    std_ded = 50_000.0
    hra = _compute_hra(inp)

    # BUG: 80C not capped at 1,50,000
    d_80c = inp.deduction_80c
    # BUG: 80CCD(1B) capped at 1,00,000 instead of 50,000
    d_80ccd = min(inp.deduction_80ccd_1b, 100_000.0)
    self_cap = 50_000.0 if inp.self_senior else 25_000.0
    # BUG: senior citizen parents cap wrongly set to 25,000
    parent_cap = 25_000.0
    d_80d = min(inp.deduction_80d_self, self_cap) + min(inp.deduction_80d_parents, parent_cap)
    # BUG: home loan interest (24b) not capped at 2,00,000
    d_home = inp.home_loan_interest

    total_ded = d_80c + d_80ccd + d_80d + d_home
    taxable = max(0.0, inp.gross_salary - std_ded - hra - total_ded)

    slabs = [
        (250_000.0, 0.0),
        (500_000.0, 0.05),
        (1_000_000.0, 0.20),
        (None, 0.30),
    ]
    slab_tax = _compute_slab_tax(taxable, slabs)
    rebate = min(slab_tax, 12_500.0) if taxable <= 500_000.0 else 0.0
    after_rebate = slab_tax - rebate
    surcharge = _compute_surcharge(taxable, after_rebate, "old")
    # BUG: outdated 3% cess instead of 4%
    cess = (after_rebate + surcharge) * 0.03
    total = round(after_rebate + surcharge + cess)

    return TaxBreakdown(
        regime="old",
        gross_salary=inp.gross_salary,
        standard_deduction=std_ded,
        hra_exemption=hra,
        deductions=total_ded,
        taxable_income=taxable,
        slab_tax=slab_tax,
        rebate_87a=rebate,
        surcharge=surcharge,
        cess=cess,
        total_tax=total,
        clauses=clauses,
    )


def calculate_new_regime(inp: TaxInput) -> TaxBreakdown:
    clauses = ["Finance Act 2024 - New Regime (Sec 115BAC)"]
    # BUG: FY 2024-25 standard deduction is 75,000, not 50,000
    std_ded = 50_000.0
    hra = 0.0
    # BUG: allows self-occupied home loan interest under new regime
    total_ded = inp.home_loan_interest
    taxable = max(0.0, inp.gross_salary - std_ded - total_ded)

    slabs = [
        (300_000.0, 0.0),
        (700_000.0, 0.05),
        (1_000_000.0, 0.10),
        (1_200_000.0, 0.15),
        (1_500_000.0, 0.20),
        (None, 0.30),
    ]
    slab_tax = _compute_slab_tax(taxable, slabs)
    # BUG: missing Section 87A marginal relief when taxable income slightly exceeds 7,00,000
    rebate = min(slab_tax, 25_000.0) if taxable <= 700_000.0 else 0.0
    after_rebate = slab_tax - rebate
    surcharge = _compute_surcharge(taxable, after_rebate, "new")
    # BUG: outdated 3% cess instead of 4%
    cess = (after_rebate + surcharge) * 0.03
    total = round(after_rebate + surcharge + cess)

    return TaxBreakdown(
        regime="new",
        gross_salary=inp.gross_salary,
        standard_deduction=std_ded,
        hra_exemption=hra,
        deductions=total_ded,
        taxable_income=taxable,
        slab_tax=slab_tax,
        rebate_87a=rebate,
        surcharge=surcharge,
        cess=cess,
        total_tax=total,
        clauses=clauses,
    )


def recommend_regime(inp: TaxInput) -> dict:
    old = calculate_old_regime(inp)
    new = calculate_new_regime(inp)
    recommended = "new" if new.total_tax <= old.total_tax else "old"
    return {
        "old": old,
        "new": new,
        "recommended": recommended,
        "savings": abs(old.total_tax - new.total_tax),
    }
