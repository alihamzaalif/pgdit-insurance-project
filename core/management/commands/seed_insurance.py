"""
Create sample insurance companies, products, and default pricing from the Bangladesh dataset.
Run: wsl .venv/bin/python manage.py seed_insurance
"""

import random
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from core.models import InsuranceCompany, InsuranceProduct, ProductPricing

INSURER_MAPPINGS = [
    {
        "insurer_name": "Agrani Insurance Company Ltd.",
        "segment": "non_life",
        "product_classes": ["fire", "marine", "motor", "engineering", "miscellaneous"],
        "premium_rule": "tariff_lookup_required",
        "source_url": ""
    },
    {
        "insurer_name": "Asia Insurance Ltd. / Asia Insurance PLC",
        "segment": "non_life",
        "product_classes": ["fire", "marine_cargo", "marine_hull", "motor", "engineering", "aviation", "money", "burglary", "personal_accident", "liability", "overseas_mediclaim"],
        "premium_rule": "quote_required",
        "source_url": "https://asiainsurancebd.com/products-services/"
    },
    {
        "insurer_name": "Bangladesh General Insurance Co. Ltd. / BGIC",
        "segment": "non_life",
        "product_classes": ["fire", "marine", "motor", "health", "personal_accident", "burglary", "all_risk", "overseas_mediclaim"],
        "premium_rule": "quote_required",
        "source_url": "https://bgicinsure.com/"
    },
    {
        "insurer_name": "Dhaka Insurance Ltd.",
        "segment": "non_life",
        "product_classes": ["motor"],
        "premium_rule": "motor_tariff_lookup_required",
        "source_url": "https://dhakainsurancebd.com/Motor/"
    },
    {
        "insurer_name": "Eastland Insurance Company Ltd.",
        "segment": "non_life",
        "product_classes": [
            "fire",
            "marine_cargo",
            "motor",
            "overseas_mediclaim",
            "personal_accident",
            "flat_apartment_owner",
            "cash_in_safe",
            "cash_in_transit",
            "cash_on_counter",
            "boiler_pressure_vessel"
        ],
        "premium_rule": "calculator_available",
        "source_url": "https://www.eastlandinsurance.com/"
    },
    {
        "insurer_name": "Green Delta Insurance PLC",
        "segment": "non_life",
        "product_classes": ["motor", "travel", "health", "fire", "marine", "burglary", "all_risk", "personal_accident", "pet_insurance"],
        "premium_rule": "calculator_or_quote_required",
        "source_url": "https://green-delta.com/"
    },
    {
        "insurer_name": "Islami Insurance Bangladesh Ltd.",
        "segment": "non_life",
        "product_classes": ["fire", "marine", "marine_hull", "motor", "engineering", "miscellaneous_takaful"],
        "premium_rule": "quote_required",
        "source_url": "https://www.islamiinsurance.com/"
    },
    {
        "insurer_name": "Meghna Insurance Company Ltd.",
        "segment": "non_life",
        "product_classes": ["marine_cargo"],
        "premium_rule": "marine_tariff_lookup_required",
        "source_url": "https://micl.com.bd/marine-insurance/"
    },
    {
        "insurer_name": "Phoenix Insurance PLC",
        "segment": "non_life",
        "product_classes": ["motor", "act_liability"],
        "premium_rule": "calculator_available",
        "source_url": "https://phoenixinsurance.com.bd/calculator/"
    },
    {
        "insurer_name": "Reliance Insurance Ltd.",
        "segment": "non_life",
        "product_classes": ["fire", "motor", "marine_cargo", "marine_hull", "engineering", "liability", "health", "overseas_mediclaim", "miscellaneous"],
        "premium_rule": "quote_required",
        "source_url": "https://www.reliance.com.bd/"
    },
    {
        "insurer_name": "Union Insurance Company Ltd.",
        "segment": "non_life",
        "product_classes": ["fire", "marine_cargo", "goods_in_transit", "motor", "burglary", "workmen_compensation"],
        "premium_rule": "quote_required",
        "source_url": "https://www.unioninsurancebd.com/"
    },
    {
        "insurer_name": "Sadharan Bima Corporation",
        "segment": "non_life",
        "product_classes": ["fire", "marine", "motor", "hull", "contractors_all_risk", "industrial_all_risk", "burglary", "fidelity_guarantee", "livestock"],
        "premium_rule": "proposal_form_or_quote_required",
        "source_url": "https://sbc.gov.bd/site/view/forms/"
    },
    {
        "insurer_name": "Akij Islami Life Insurance Company",
        "segment": "life",
        "product_classes": ["endowment", "three_stage_payment", "five_stage_payment", "single_premium", "child_education", "dps", "hajj_umrah", "corporate", "bancassurance"],
        "premium_rule": "calculator_available",
        "source_url": "https://www.akijtakafullife.com.bd/"
    },
    {
        "insurer_name": "Alpha Islami Life Insurance Ltd.",
        "segment": "life",
        "product_classes": ["anticipated_endowment", "pension", "denmohor", "dps", "education_protection", "hajj", "ordinary_endowment", "single_premium"],
        "premium_rule": "calculator_available",
        "source_url": "https://www.alphalife.com.bd/premium-calculator/"
    },
    {
        "insurer_name": "Best Life Insurance Company Ltd.",
        "segment": "life",
        "product_classes": ["monthly_savings", "denmohor", "hajj", "education_expense", "single_savings", "child_safety", "pension"],
        "premium_rule": "calculator_available",
        "source_url": "https://www.bestlifebd.com/premium-calculator"
    },
    {
        "insurer_name": "Delta Life Insurance Company Ltd.",
        "segment": "life",
        "product_classes": ["ordinary_life", "microinsurance", "group_life", "health", "overseas_mediclaim"],
        "premium_rule": "calculator_available",
        "source_url": "https://www.deltalife.org/premium/calculate"
    },
    {
        "insurer_name": "Fareast Islami Life Insurance Ltd.",
        "segment": "life",
        "product_classes": ["endowment", "pension", "hajj", "denmohor", "single_premium", "child_protection", "money_back", "joint_life", "term_assurance"],
        "premium_rule": "calculator_available",
        "source_url": "https://fareastislamilife.com/premium/calculator"
    },
    {
        "insurer_name": "Jiban Bima Corporation",
        "segment": "life",
        "product_classes": ["life_insurance"],
        "premium_rule": "calculator_available",
        "source_url": "https://ebima.gov.bd/common/premium-calculation"
    },
    {
        "insurer_name": "Golden Life Insurance Ltd.",
        "segment": "life",
        "product_classes": ["individual_bima", "takaful_bima", "mudaraba_islami", "dps", "greho_kallayan"],
        "premium_rule": "calculator_available",
        "source_url": "https://www.goldenlife-insurance.com/"
    },
    {
        "insurer_name": "Homeland Life Insurance Company Ltd.",
        "segment": "life",
        "product_classes": ["ordinary_life", "single_premium", "pension", "child_development", "hajj", "dps", "education", "denmohor"],
        "premium_rule": "calculator_available",
        "source_url": "https://homelandlife.com/premcalculator"
    },
    {
        "insurer_name": "National Life Insurance Co. Ltd.",
        "segment": "life",
        "product_classes": ["endowment", "child_insurance", "dps", "islami_takaful", "savings"],
        "premium_rule": "calculator_available",
        "source_url": "https://www.nlibd.com/premium-calculator"
    },
    {
        "insurer_name": "Shanta Life Insurance Company Ltd.",
        "segment": "life",
        "product_classes": ["individual", "corporate", "bancassurance", "microinsurance", "child_education", "endowment"],
        "premium_rule": "calculator_available",
        "source_url": "https://shantalife.com/"
    },
    {
        "insurer_name": "Sonali Life Insurance Co. Ltd.",
        "segment": "life",
        "product_classes": ["ordinary_endowment", "savings", "shariah_compliant_life"],
        "premium_rule": "calculator_available",
        "source_url": "https://www.sonalilife.com/"
    },
    {
        "insurer_name": "MetLife Bangladesh",
        "segment": "life",
        "product_classes": ["education", "savings", "investment", "critical_illness", "hospital_care", "retirement", "takaful_dps", "group_life", "group_medical", "bancassurance"],
        "premium_rule": "quote_or_calculator_required",
        "source_url": "https://www.metlife.com.bd/"
    },
    # Educational Mock Company
    {
        "insurer_name": "Market Example",
        "segment": "life",
        "product_classes": ["term_assurance", "endowment"],
        "premium_rule": "illustrative_only",
        "source_url": "https://www.insurancenews24.com/english/underwriter/methods-of-insurance-premium-calculation-in-bangladesh/"
    }
]


class Command(BaseCommand):
    help = 'Seed Bangladesh insurance companies, products, and premium rules'

    def handle(self, *args, **options):
        # Delete old seeded records first to clean the database safely
        from core.models import InsuranceQuote, InsuranceAssessment
        InsuranceQuote.objects.all().delete()
        InsuranceAssessment.objects.all().delete()
        InsuranceProduct.objects.all().delete()
        InsuranceCompany.objects.all().delete()
        self.stdout.write(self.style.WARNING("Cleared existing quotes, assessments, products, and companies."))

        created_companies = 0
        created_products = 0

        for i, item in enumerate(INSURER_MAPPINGS):
            name = item["insurer_name"]
            slug = slugify(name.replace("/", " ").replace(".", ""))
            company, co_created = InsuranceCompany.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "description": f"{item['segment'].title()} insurer in Bangladesh.",
                    "is_active": True,
                    "display_order": i
                }
            )
            if co_created:
                created_companies += 1

            for p_class in item["product_classes"]:
                # Map product class to assessment category and product type
                if p_class in ("motor", "act_liability"):
                    category = "car"
                    ptype = "vehicle"
                elif item["segment"] == "life" or p_class in ("health", "personal_accident", "overseas_mediclaim", "travel"):
                    category = "personal"
                    ptype = "health" if p_class in ("health", "overseas_mediclaim") else "life"
                else:
                    category = "business"
                    ptype = "business"

                # Generate a clean display name
                if p_class == "act_liability":
                    p_name = "Act Liability Motor Cover"
                else:
                    p_name = p_class.replace("_", " ").title() + " Policy"

                product, prod_created = InsuranceProduct.objects.get_or_create(
                    company=company,
                    name=p_name,
                    defaults={
                        "product_type": ptype,
                        "assessment_category": category,
                        "description": f"{p_name} offered by {name}.",
                        "is_active": True,
                        "product_class": p_class,
                        "premium_rule": item["premium_rule"],
                        "source_url": item["source_url"]
                    }
                )
                if prod_created:
                    created_products += 1

                # Add random variation factor so each product has slightly different base rates
                variation = random.uniform(0.8, 1.2)

                # Create default pricing if they have a generic rule and are not quote/tariff-only
                ProductPricing.objects.get_or_create(
                    product=product,
                    defaults={
                        "base_premium_low": int(1500 * variation),
                        "base_premium_medium": int(3000 * variation),
                        "base_premium_high": int(5500 * variation),
                        "income_factor_percent": 0.0050 * random.uniform(0.9, 1.1),
                        "age_surcharge_30": int(300 * variation),
                        "age_surcharge_40": int(800 * variation),
                        "age_surcharge_50": int(1500 * variation),
                        "smoker_surcharge": int(2000 * variation),
                        "health_condition_surcharge": int(1500 * variation),
                        "dependent_surcharge": int(500 * variation),
                        "min_premium": int(500 * variation),
                        "max_premium": int(30000 * variation),
                        "vehicle_year_surcharge": int(200 * variation),
                        "vehicle_suv_multiplier": 1.15 + random.uniform(-0.05, 0.1),
                        "vehicle_commercial_multiplier": 1.35 + random.uniform(-0.1, 0.2),
                        "revenue_factor_percent": 0.0030 * random.uniform(0.8, 1.2),
                        "employee_surcharge": int(400 * variation),
                        "high_risk_industry_surcharge": int(2500 * variation),
                    }
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully seeded database: {created_companies} companies and {created_products} products."
            )
        )
