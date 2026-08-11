from django.test import TestCase
from decimal import Decimal
from core.models import InsuranceCompany, InsuranceProduct
from core.recommendation_engine import generate_quotes_for_assessment


class PremiumCalculatorTestCase(TestCase):
    def setUp(self):
        # Create companies
        self.phoenix = InsuranceCompany.objects.create(
            name="Phoenix Insurance PLC",
            slug="phoenix-insurance-plc",
            is_active=True
        )
        self.market = InsuranceCompany.objects.create(
            name="Market Example",
            slug="market-example",
            is_active=True
        )
        self.generic = InsuranceCompany.objects.create(
            name="Generic Bangladesh Non-Life",
            slug="generic-bangladesh-non-life",
            is_active=True
        )

        # Create products matching dataset rate mappings
        self.phoenix_motor = InsuranceProduct.objects.create(
            company=self.phoenix,
            name="Act Liability Motor Cover",
            product_type="vehicle",
            assessment_category="car",
            product_class="motor",
            premium_rule="calculator_available",
            is_active=True
        )

        self.life_term = InsuranceProduct.objects.create(
            company=self.market,
            name="20-Year Term Assurance Policy",
            product_type="life",
            assessment_category="personal",
            product_class="term_assurance",
            premium_rule="illustrative_only",
            is_active=True
        )

        self.life_endowment = InsuranceProduct.objects.create(
            company=self.market,
            name="20-Year With-Profit Endowment Policy",
            product_type="life",
            assessment_category="personal",
            product_class="endowment",
            premium_rule="illustrative_only",
            is_active=True
        )

        self.marine = InsuranceProduct.objects.create(
            company=self.generic,
            name="Marine Cargo Policy",
            product_type="business",
            assessment_category="business",
            product_class="marine_cargo",
            premium_rule="tariff_lookup_required",
            is_active=True
        )

    def test_phoenix_motor_act_liability(self):
        form_data = {
            "age": "35",
            "vehicle_year": "2018",
            "vehicle_type": "sedan",
            "vehicle_make": "Toyota"
        }
        result = generate_quotes_for_assessment("car", form_data)
        quotes = result["quotes"]
        
        # Check that Phoenix quote was computed correctly
        phoenix_quote = next(q for q in quotes if q["company"] == self.phoenix)
        self.assertEqual(phoenix_quote["estimated_premium"], 224.25)
        self.assertEqual(phoenix_quote["net_premium"], 195.0)
        self.assertEqual(phoenix_quote["vat_rate"], 0.15)
        self.assertEqual(phoenix_quote["vat_amount"], 29.25)
        self.assertEqual(phoenix_quote["gross_premium"], 224.25)
        self.assertEqual(phoenix_quote["status"], "published_numeric_example")

    def test_life_term_assurance(self):
        form_data = {
            "age": "35", # qx = 0.003
            "sum_assured": "2000000",
            "policy_term_years": "20",
            "payment_mode": "Yearly",
            "plan_code": "without_profit_term_cover"
        }
        result = generate_quotes_for_assessment("personal", form_data)
        quotes = result["quotes"]
        
        term_quote = next(q for q in quotes if q["product"] == self.life_term)
        # Net = 2,000,000 * 0.003 = 6000
        # Gross annual = 6000 / (1 - 0.2232) = 7724.0
        # Gross = 7724.0 + 100 stamp duty = 7824.0
        self.assertEqual(term_quote["net_premium"], 6000.0)
        self.assertEqual(term_quote["gross_premium"], 7824.0)
        self.assertEqual(term_quote["stamp_duty"], 100.0)
        self.assertEqual(term_quote["status"], "illustrative_only")

    def test_life_endowment(self):
        form_data = {
            "age": "30",
            "sum_assured": "1000000",
            "policy_term_years": "20",
            "payment_mode": "Yearly",
            "plan_code": "with_profit_endowment"
        }
        result = generate_quotes_for_assessment("personal", form_data)
        quotes = result["quotes"]
        
        endowment_quote = next(q for q in quotes if q["product"] == self.life_endowment)
        # Net = (1,000,000 * (41143 / 1,000,000)) * (1.0 age factor) = 41143
        # Gross = 41143 / (1 - 0.2484) = 54740.55
        # Gross total = 54740.55 + 100 stamp duty = 54840.55
        self.assertEqual(endowment_quote["net_premium"], 41143.0)
        self.assertEqual(endowment_quote["gross_premium"], 54840.55)
        self.assertEqual(endowment_quote["status"], "illustrative_only")

    def test_marine_cargo_tariff_lookup(self):
        form_data = {
            "c_and_f_value": "1000000",
            "cargo_type": "Garments"
        }
        result = generate_quotes_for_assessment("business", form_data)
        quotes = result["quotes"]
        
        marine_quote = next(q for q in quotes if q["product"] == self.marine)
        self.assertIsNone(marine_quote["estimated_premium"])
        self.assertIsNone(marine_quote["net_premium"])
        self.assertEqual(marine_quote["status"], "tariff_lookup_required")
        self.assertIn("Estimated Sum Insured (C&F * 1.10): BDT 1,100,000.00", marine_quote["explanation"])
