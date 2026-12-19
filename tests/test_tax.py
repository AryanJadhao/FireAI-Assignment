import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rules_engine import TaxInput, calculate_old_regime, calculate_new_regime
from llm_compiled import calculate_from_compiled
from parser import parse_plain_language


class TestIncomeTaxFY2024_25(unittest.TestCase):
    def test_new_regime_standard_deduction_75k(self):
        # Taxable = 7,75,000 - 75,000 = 7,00,000 -> 87A rebate makes tax 0
        res = calculate_new_regime(TaxInput(gross_salary=775_000))
        self.assertEqual(res.standard_deduction, 75_000)
        self.assertEqual(res.total_tax, 0)

    def test_new_regime_87a_marginal_relief(self):
        # Taxable = 7,85,000 - 75,000 = 7,10,000 -> excess over 7L is 10,000 (+4% cess = 10,400)
        res = calculate_new_regime(TaxInput(gross_salary=785_000))
        self.assertEqual(res.total_tax, 10_400)

    def test_new_regime_cess_4_percent(self):
        # Taxable = 10,75,000 - 75,000 = 10,00,000 -> slab tax = 20,000 + 30,000 = 50,000; +4% cess = 52,000
        res = calculate_new_regime(TaxInput(gross_salary=1_075_000))
        self.assertEqual(res.total_tax, 52_000)

    def test_new_regime_no_home_loan_deduction(self):
        # Sec 24(b) self-occupied home loan interest is NOT deductible under New Regime
        res = calculate_new_regime(TaxInput(gross_salary=1_075_000, home_loan_interest=200_000))
        self.assertEqual(res.total_tax, 52_000)

    def test_old_regime_80c_cap(self):
        # 80C capped at 1,50,000
        res = calculate_old_regime(TaxInput(gross_salary=1_000_000, deduction_80c=300_000))
        # Taxable = 10L - 50k - 1.5L = 8L -> tax = 12.5k + 60k = 72.5k; +4% cess = 75,400
        self.assertEqual(res.total_tax, 75_400)

    def test_old_regime_80ccd_1b_cap(self):
        # 80CCD(1B) capped at 50,000
        res = calculate_old_regime(TaxInput(gross_salary=1_000_000, deduction_80ccd_1b=100_000))
        # Taxable = 9L -> tax = 12.5k + 80k = 92.5k; +4% cess = 96,200
        self.assertEqual(res.total_tax, 96_200)

    def test_old_regime_80d_senior_parents_cap(self):
        res = calculate_old_regime(
            TaxInput(gross_salary=1_000_000, deduction_80d_parents=50_000, parents_senior=True)
        )
        # Taxable = 9L -> tax = 92.5k; +4% cess = 96,200
        self.assertEqual(res.total_tax, 96_200)

    def test_old_regime_hra_metro(self):
        # min(hra=300k, 50%*basic=250k, rent-10%*basic=240k-50k=190k) = 190k
        res = calculate_old_regime(
            TaxInput(gross_salary=1_000_000, basic_salary=500_000, hra_received=300_000, rent_paid=240_000, is_metro=True)
        )
        self.assertEqual(res.hra_exemption, 190_000)

    def test_old_regime_home_loan_cap(self):
        res = calculate_old_regime(TaxInput(gross_salary=1_000_000, home_loan_interest=350_000))
        self.assertLessEqual(res.deductions, 200_000)

    def test_surcharge_new_regime_cap_25_percent(self):
        res = calculate_new_regime(TaxInput(gross_salary=6_00_00_000))
        # Surcharge under New Regime is capped at 25% of slab tax
        self.assertAlmostEqual(res.surcharge, res.slab_tax * 0.25, delta=1)

    def test_compiled_rules_matches_fy2024_25(self):
        self.assertEqual(calculate_from_compiled(TaxInput(gross_salary=1_075_000), "new"), 52_000)

    def test_parser_asks_clarifying_question_on_hinglish_incomplete(self):
        parsed = parse_plain_language("Mera salary 12 lakh hai, tax batao")
        self.assertEqual(parsed["input"].gross_salary, 1_200_000)
        self.assertGreater(len(parsed["clarifying_questions"]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
