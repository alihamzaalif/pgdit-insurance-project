"""
Insurance Recommendation Engine
-------------------------------
Rule-based quotes from admin-configured companies, products, and pricing.
"""

from decimal import Decimal

from .models import InsuranceProduct, ProductPricing

HIGH_RISK_BUSINESS_TYPES = {'construction', 'transport'}


def _bool_choice(value):
    return value in (True, 'True', 'true', '1', 1)


def calculate_personal_risk_score(age, monthly_income, is_smoker, num_dependents, has_health_condition):
    score = 0
    if age < 25:
        score += 2
    elif age < 35:
        score += 1
    elif age < 50:
        score += 2
    else:
        score += 4

    income = float(monthly_income)
    if income < 15000:
        score += 3
    elif income < 40000:
        score += 2
    elif income < 80000:
        score += 1

    if is_smoker:
        score += 4

    if num_dependents == 0:
        pass
    elif num_dependents <= 2:
        score += 2
    elif num_dependents <= 4:
        score += 3
    else:
        score += 5

    if has_health_condition:
        score += 5

    return score


def calculate_car_risk_score(age, vehicle_year, vehicle_type):
    from datetime import date

    score = 0
    current_year = date.today().year

    if age < 25:
        score += 4
    elif age < 30:
        score += 2
    elif age >= 60:
        score += 3

    if vehicle_year:
        vehicle_age = current_year - int(vehicle_year)
        if vehicle_age > 15:
            score += 5
        elif vehicle_age > 10:
            score += 3
        elif vehicle_age > 5:
            score += 2

    if vehicle_type in ('suv', 'commercial', 'motorcycle'):
        score += 2
    if vehicle_type == 'commercial':
        score += 2

    return score


def calculate_business_risk_score(annual_revenue, num_employees, business_type):
    score = 0
    revenue = float(annual_revenue or 0)

    if revenue < 500000:
        score += 2
    elif revenue < 2000000:
        score += 3
    elif revenue < 10000000:
        score += 4
    else:
        score += 5

    if num_employees == 0:
        score += 0
    elif num_employees <= 10:
        score += 2
    elif num_employees <= 50:
        score += 4
    else:
        score += 6

    if business_type in HIGH_RISK_BUSINESS_TYPES:
        score += 4

    return score


def classify_risk(score):
    if score <= 5:
        return 'Low'
    if score <= 10:
        return 'Medium'
    return 'High'


def _base_premium(pricing, risk_level):
    mapping = {
        'Low': pricing.base_premium_low,
        'Medium': pricing.base_premium_medium,
        'High': pricing.base_premium_high,
    }
    return float(mapping[risk_level])


def _clamp_premium(total, pricing):
    return round(
        max(float(pricing.min_premium), min(total, float(pricing.max_premium))),
        2,
    )


def estimate_personal_premium(pricing, risk_level, monthly_income, age, is_smoker,
                              has_health_condition, num_dependents):
    total = _base_premium(pricing, risk_level)
    total += float(monthly_income) * float(pricing.income_factor_percent)

    if age >= 50:
        total += float(pricing.age_surcharge_50)
    elif age >= 40:
        total += float(pricing.age_surcharge_40)
    elif age >= 30:
        total += float(pricing.age_surcharge_30)

    if is_smoker:
        total += float(pricing.smoker_surcharge)
    if has_health_condition:
        total += float(pricing.health_condition_surcharge)
    total += num_dependents * float(pricing.dependent_surcharge)

    return _clamp_premium(total, pricing)


def estimate_car_premium(pricing, risk_level, monthly_income, age, vehicle_year, vehicle_type):
    from datetime import date

    total = _base_premium(pricing, risk_level)
    total += float(monthly_income or 0) * float(pricing.income_factor_percent)

    if age >= 50:
        total += float(pricing.age_surcharge_50)
    elif age >= 40:
        total += float(pricing.age_surcharge_40)

    if vehicle_year:
        vehicle_age = max(0, date.today().year - int(vehicle_year) - 5)
        total += vehicle_age * float(pricing.vehicle_year_surcharge)

    multiplier = Decimal('1.00')
    if vehicle_type == 'suv':
        multiplier = pricing.vehicle_suv_multiplier
    elif vehicle_type in ('commercial', 'motorcycle'):
        multiplier = pricing.vehicle_commercial_multiplier

    total = float(Decimal(str(total)) * multiplier)
    return _clamp_premium(total, pricing)


def estimate_business_premium(pricing, risk_level, annual_revenue, num_employees, business_type):
    total = _base_premium(pricing, risk_level)
    total += float(annual_revenue or 0) * float(pricing.revenue_factor_percent)
    total += num_employees * float(pricing.employee_surcharge)

    if business_type in HIGH_RISK_BUSINESS_TYPES:
        total += float(pricing.high_risk_industry_surcharge)

    return _clamp_premium(total, pricing)


def _generate_personal_explanation(company_name, product_name, risk_level, premium, reasons):
    risk_desc = {
        'Low': 'minimal financial and health risk factors',
        'Medium': 'moderate risk factors that need attention',
        'High': 'significant risk factors requiring comprehensive coverage',
    }[risk_level]
    text = (
        f'<strong>{company_name}</strong> — {product_name}: classified as '
        f'<strong>{risk_level} Risk</strong> ({risk_desc}). '
    )
    if reasons:
        text += 'Factors: ' + ' '.join(reasons) + ' '
    text += f'Estimated monthly premium: <strong>BDT {premium:,.2f}</strong>.'
    return text


def _generate_car_explanation(company_name, product_name, risk_level, premium, vehicle_make, vehicle_year):
    return (
        f'<strong>{company_name}</strong> — {product_name}: '
        f'<strong>{risk_level} Risk</strong> for your '
        f'{vehicle_make or "vehicle"} ({vehicle_year or "N/A"}). '
        f'Estimated monthly premium: <strong>BDT {premium:,.2f}</strong>.'
    )


def _generate_business_explanation(company_name, product_name, risk_level, premium, business_name):
    return (
        f'<strong>{company_name}</strong> — {product_name}: '
        f'<strong>{risk_level} Risk</strong> for {business_name or "your business"}. '
        f'Estimated monthly premium: <strong>BDT {premium:,.2f}</strong>.'
    )


def get_active_products(category):
    return (
        InsuranceProduct.objects.filter(
            is_active=True,
            company__is_active=True,
            assessment_category=category,
        )
        .select_related('company', 'pricing')
    )


def calculate_new_quote(product, category, form_data, general_risk_level):
    """
    Computes a premium breakdown dictionary for a specific product and form data.
    Returns a dict with:
      net_premium: float or None
      vat_rate: float
      vat_amount: float or None
      stamp_duty: float or None
      gross_premium: float or None
      status: str
      explanation: str
      source_url: str
    """
    pricing = getattr(product, 'pricing', None)
    
    # 1. Phoenix Motor Act Liability
    if product.product_class == 'motor' and product.premium_rule == 'calculator_available' and 'phoenix' in product.company.slug:
        net = 195.0
        vat_rate = 0.15
        vat_amount = round(net * vat_rate, 2)
        gross = net + vat_amount
        return {
            'net_premium': net,
            'vat_rate': vat_rate,
            'vat_amount': vat_amount,
            'stamp_duty': 0.0,
            'gross_premium': gross,
            'status': 'published_numeric_example',
            'explanation': (
                f"<strong>{product.company.name}</strong> — {product.name}: "
                f"Basic premium (100.00) + Driver (50.00) + Passenger (45.00) = Net BDT {net:,.2f}. "
                f"Including 15% VAT (BDT {vat_amount:,.2f}). Total BDT {gross:,.2f}."
            ),
            'source_url': 'https://phoenixinsurance.com.bd/calculator/'
        }

    # 2. Life 20-Year Term Assurance (worked example)
    elif product.product_class == 'term_assurance' and product.premium_rule == 'illustrative_only':
        age = int(form_data.get('age') or 35)
        sum_assured = float(form_data.get('sum_assured') or 2000000)
        
        # Calculate mortality rate based on age
        if age < 30:
            qx = 0.0015
        elif age < 40:
            qx = 0.0030
        elif age < 50:
            qx = 0.0050
        else:
            qx = 0.0100

        net = sum_assured * qx
        loading = 0.2232
        gross_annual = net / (1.0 - loading)
        stamp_duty = 100.0
        total = gross_annual + stamp_duty
        return {
            'net_premium': round(net, 2),
            'vat_rate': 0.0,
            'vat_amount': 0.0,
            'stamp_duty': stamp_duty,
            'gross_premium': round(total, 2),
            'status': 'illustrative_only',
            'explanation': (
                f"<strong>{product.company.name}</strong> — {product.name}: "
                f"Illustrative 20-Year Term Cover (Without Profit). "
                f"Mortality rate qx={qx} at age {age}. "
                f"Annual Net Premium: BDT {net:,.2f}. Gross Premium (with 22.32% loading): BDT {gross_annual:,.2f}. "
                f"Stamp Duty: BDT {stamp_duty:,.2f}."
            ),
            'source_url': 'https://www.insurancenews24.com/english/underwriter/methods-of-insurance-premium-calculation-in-bangladesh/'
        }

    # 3. Life With-Profit Endowment (worked example)
    elif product.product_class == 'endowment' and product.premium_rule == 'illustrative_only':
        age = int(form_data.get('age') or 30)
        sum_assured = float(form_data.get('sum_assured') or 1000000)
        
        # Proportional to worked example (41143 net for 1M sum assured at age 30)
        age_factor = 1.0 + (max(0, age - 30) * 0.02) # Increase 2% per year above 30
        net = (sum_assured * (41143.0 / 1000000.0)) * age_factor
        loading = 0.2484
        gross_annual = net / (1.0 - loading)
        stamp_duty = 100.0
        total = gross_annual + stamp_duty
        return {
            'net_premium': round(net, 2),
            'vat_rate': 0.0,
            'vat_amount': 0.0,
            'stamp_duty': stamp_duty,
            'gross_premium': round(total, 2),
            'status': 'illustrative_only',
            'explanation': (
                f"<strong>{product.company.name}</strong> — {product.name}: "
                f"Illustrative With-Profit Endowment Plan. "
                f"Annual Net Premium: BDT {net:,.2f} (proportional to sum assured at age {age}). "
                f"Gross Premium (with 24.84% loading): BDT {gross_annual:,.2f}. Stamp Duty: BDT {stamp_duty:,.2f}."
            ),
            'source_url': 'https://www.insurancenews24.com/english/underwriter/methods-of-insurance-premium-calculation-in-bangladesh/'
        }

    # 4. Marine Cargo Generic
    elif product.product_class in ('marine', 'marine_cargo') or 'marine' in product.name.lower():
        cf_val = float(form_data.get('c_and_f_value') or 0)
        if cf_val <= 0:
            cf_val = 1000000.0 # Default fallback C&F value for demo if not provided
        
        # Formula: Sum Insured = C&F * 1.10
        sum_insured = cf_val * 1.10
        
        if product.premium_rule == 'tariff_lookup_required':
            return {
                'net_premium': None,
                'vat_rate': 0.15,
                'vat_amount': None,
                'stamp_duty': None,
                'gross_premium': None,
                'status': 'tariff_lookup_required',
                'explanation': (
                    f"<strong>{product.company.name}</strong> — {product.name}: "
                    f"Marine Cargo premium is subject to regulatory tariff lookup. "
                    f"C&F Value: BDT {cf_val:,.2f}. Estimated Sum Insured (C&F * 1.10): BDT {sum_insured:,.2f}."
                ),
                'source_url': product.source_url or 'https://micl.com.bd/marine-insurance/'
            }
        else:
            return {
                'net_premium': None,
                'vat_rate': 0.15,
                'vat_amount': None,
                'stamp_duty': None,
                'gross_premium': None,
                'status': 'quote_required',
                'explanation': (
                    f"<strong>{product.company.name}</strong> — {product.name}: "
                    f"Direct quote required from insurer. "
                    f"C&F Value: BDT {cf_val:,.2f}. Estimated Sum Insured (C&F * 1.10): BDT {sum_insured:,.2f}."
                ),
                'source_url': product.source_url or 'https://micl.com.bd/marine-insurance/'
            }

    # 5. Non-Life Products: Tariff Lookup / Quote Required
    elif product.premium_rule in ('tariff_lookup_required', 'motor_tariff_lookup_required', 'marine_tariff_lookup_required'):
        vat_rate = 0.15
        return {
            'net_premium': None,
            'vat_rate': vat_rate,
            'vat_amount': None,
            'stamp_duty': None,
            'gross_premium': None,
            'status': 'tariff_lookup_required',
            'explanation': (
                f"<strong>{product.company.name}</strong> — {product.name}: "
                f"Subject to IDRA/CRC regulatory tariff lookup. Please contact underwriter."
            ),
            'source_url': product.source_url or 'https://green-delta.com/how-insurance-premiums-are-calculated-in-bangladesh/'
        }

    elif product.premium_rule in ('quote_required', 'calculator_or_quote_required', 'proposal_form_or_quote_required', 'calculator_available'):
        # For non-life, VAT applies
        is_non_life = product.product_type in ('vehicle', 'business', 'comprehensive') or product.product_class in ('motor', 'fire', 'marine', 'marine_cargo', 'engineering', 'miscellaneous')
        vat_rate = 0.15 if is_non_life else 0.0
        return {
            'net_premium': None,
            'vat_rate': vat_rate,
            'vat_amount': None,
            'stamp_duty': None,
            'gross_premium': None,
            'status': 'quote_required' if product.premium_rule != 'calculator_available' else 'calculator_available',
            'explanation': (
                f"<strong>{product.company.name}</strong> — {product.name}: "
                f"Custom quote or insurer calculator required. Static rates not published."
            ),
            'source_url': product.source_url or 'https://green-delta.com/'
        }

    # 6. Fallback to existing logic if pricing exists
    elif pricing:
        vat_rate = 0.15 if category in ('car', 'business') else 0.0
        
        if category == 'personal':
            age = int(form_data.get('age') or 35)
            monthly_income = float(form_data.get('monthly_income') or 30000)
            is_smoker = _bool_choice(form_data.get('is_smoker'))
            has_health_condition = _bool_choice(form_data.get('has_health_condition'))
            num_dependents = int(form_data.get('num_dependents') or 0)
            
            gross = estimate_personal_premium(
                pricing, general_risk_level, monthly_income, age,
                is_smoker, has_health_condition, num_dependents
            )
        elif category == 'car':
            age = int(form_data.get('age') or 35)
            monthly_income = float(form_data.get('monthly_income') or 0)
            vehicle_year = int(form_data.get('vehicle_year') or 2018)
            vehicle_type = form_data.get('vehicle_type', 'sedan')
            
            gross = estimate_car_premium(
                pricing, general_risk_level, monthly_income, age, vehicle_year, vehicle_type
            )
        else: # business
            annual_revenue = float(form_data.get('annual_revenue') or 1000000)
            num_employees = int(form_data.get('num_employees') or 0)
            business_type = form_data.get('business_type', 'retail')
            
            gross = estimate_business_premium(
                pricing, general_risk_level, annual_revenue, num_employees, business_type
            )

        net = gross / (1.0 + vat_rate)
        vat_amount = gross - net
        return {
            'net_premium': round(net, 2),
            'vat_rate': vat_rate,
            'vat_amount': round(vat_amount, 2),
            'stamp_duty': 0.0,
            'gross_premium': gross,
            'status': 'published_numeric_example' if product.premium_rule == 'published_numeric_example' else 'illustrative_only',
            'explanation': (
                f"<strong>{product.company.name}</strong> — {product.name}: "
                f"Estimated monthly premium based on rule engine. "
                f"Net: BDT {net:,.2f}, VAT (15%): BDT {vat_amount:,.2f}, Gross: BDT {gross:,.2f}."
            ),
            'source_url': product.source_url or 'https://green-delta.com/'
        }

    # 7. Absolute Fallback
    else:
        is_non_life = category in ('car', 'business')
        vat_rate = 0.15 if is_non_life else 0.0
        return {
            'net_premium': None,
            'vat_rate': vat_rate,
            'vat_amount': None,
            'stamp_duty': None,
            'gross_premium': None,
            'status': 'quote_required',
            'explanation': f"<strong>{product.company.name}</strong> — {product.name}: Premium quote required.",
            'source_url': product.source_url or 'https://green-delta.com/'
        }


def generate_quotes_for_assessment(category, form_data):
    """
    Returns dict: risk_level, risk_score, quotes list.
    Each quote: company, product, risk_level, estimated_premium, explanation,
    plus net_premium, vat_rate, vat_amount, stamp_duty, gross_premium, status, source_url.
    """
    quotes = []
    risk_level = 'Medium'
    score = 0

    if category == 'personal':
        age = int(form_data.get('age') or 35)
        monthly_income = float(form_data.get('monthly_income') or 0)
        is_smoker = _bool_choice(form_data.get('is_smoker'))
        has_health_condition = _bool_choice(form_data.get('has_health_condition'))
        num_dependents = int(form_data.get('num_dependents') or 0)

        score = calculate_personal_risk_score(
            age, monthly_income, is_smoker, num_dependents, has_health_condition
        )
        risk_level = classify_risk(score)

    elif category == 'car':
        age = int(form_data.get('age') or 35)
        vehicle_year = int(form_data.get('vehicle_year') or 2018)
        vehicle_type = form_data.get('vehicle_type', 'sedan')

        score = calculate_car_risk_score(age, vehicle_year, vehicle_type)
        risk_level = classify_risk(score)

    else:  # business
        annual_revenue = float(form_data.get('annual_revenue') or 0)
        num_employees = int(form_data.get('num_employees') or 0)
        business_type = form_data.get('business_type', 'retail')

        score = calculate_business_risk_score(annual_revenue, num_employees, business_type)
        risk_level = classify_risk(score)

    # Calculate for all active products in this category
    for product in get_active_products(category):
        result = calculate_new_quote(product, category, form_data, risk_level)
        quotes.append({
            'company': product.company,
            'product': product,
            'risk_level': risk_level,
            'estimated_premium': result['gross_premium'],
            'explanation': result['explanation'],
            'net_premium': result['net_premium'],
            'vat_rate': result['vat_rate'],
            'vat_amount': result['vat_amount'],
            'stamp_duty': result['stamp_duty'],
            'gross_premium': result['gross_premium'],
            'status': result['status'],
            'source_url': result['source_url'],
        })

    # Sort quotes: quotes with premium first (lowest to highest), then quotes with None premium.
    quotes.sort(key=lambda q: (q['estimated_premium'] is None, q['estimated_premium'] or 999999999.0))
    for i, q in enumerate(quotes):
        q['rank'] = i + 1
        q['is_recommended'] = (i == 0 and q['estimated_premium'] is not None)

    return {
        'risk_level': risk_level if quotes else 'Medium',
        'risk_score': score if quotes else 0,
        'quotes': quotes,
    }


# Legacy helper for any code still calling the old API.
def get_recommendation(form_data):
    result = generate_quotes_for_assessment('personal', form_data)
    best = result['quotes'][0] if result['quotes'] else None
    if not best:
        return {
            'risk_level': 'Medium',
            'risk_score': 0,
            'recommended_plan': 'Health Insurance',
            'estimated_premium': 0,
            'explanation': 'No active products configured. Add companies in admin.',
            'is_smoker': _bool_choice(form_data.get('is_smoker')),
            'has_health_condition': _bool_choice(form_data.get('has_health_condition')),
        }
    return {
        'risk_level': best['risk_level'],
        'risk_score': result['risk_score'],
        'recommended_plan': best['product'].name,
        'estimated_premium': best['estimated_premium'],
        'explanation': best['explanation'],
        'is_smoker': _bool_choice(form_data.get('is_smoker')),
        'has_health_condition': _bool_choice(form_data.get('has_health_condition')),
    }
