"""
Insurance Recommendation Engine
--------------------------------
Pure rule-based logic to:
1. Calculate risk score
2. Classify risk level (Low / Medium / High)
3. Recommend best insurance type
4. Estimate monthly premium
5. Generate human-readable explanation
"""


def calculate_risk_score(age, monthly_income, is_smoker, num_dependents, has_health_condition):
    """
    Returns an integer risk score based on input factors.
    Higher score = higher risk.
    """
    score = 0

    # Age risk: young adults and seniors are higher risk
    if age < 25:
        score += 2
    elif age < 35:
        score += 1
    elif age < 50:
        score += 2
    else:
        score += 4  # 50+ significantly higher risk

    # Income risk: lower income = less financial cushion
    if monthly_income < 15000:
        score += 3
    elif monthly_income < 40000:
        score += 2
    elif monthly_income < 80000:
        score += 1
    else:
        score += 0  # High income = lower financial risk

    # Smoking is a major health risk factor
    if is_smoker:
        score += 4

    # More dependents = higher family financial risk
    if num_dependents == 0:
        score += 0
    elif num_dependents <= 2:
        score += 2
    elif num_dependents <= 4:
        score += 3
    else:
        score += 5  # Large family = high risk

    # Pre-existing condition is a significant health risk
    if has_health_condition:
        score += 5

    return score


def classify_risk(score):
    """Classify risk level from score."""
    if score <= 5:
        return 'Low'
    elif score <= 10:
        return 'Medium'
    else:
        return 'High'


def recommend_plan(risk_level, age, num_dependents, has_health_condition, is_smoker, monthly_income):
    """
    Recommends the most suitable insurance plan based on risk profile.
    """
    if has_health_condition or (is_smoker and age > 40):
        return 'Health Insurance'
    elif num_dependents >= 3 or (num_dependents >= 1 and risk_level == 'High'):
        return 'Family Insurance'
    elif risk_level == 'High' or age >= 50:
        return 'Life Insurance'
    elif monthly_income > 60000 and num_dependents == 0:
        return 'Vehicle Insurance'
    elif risk_level == 'Medium' and num_dependents >= 1:
        return 'Family Insurance'
    else:
        return 'Health Insurance'


def estimate_premium(risk_level, monthly_income, age, is_smoker, has_health_condition, num_dependents):
    """
    Estimates a realistic monthly insurance premium in BDT.
    Formula: base rate + income % + risk adjustments
    """
    # Base premium by risk level
    base = {'Low': 1500, 'Medium': 3000, 'High': 5500}[risk_level]

    # Income-based adjustment (0.5% of monthly income)
    income_factor = float(monthly_income) * 0.005

    # Age surcharge
    age_factor = 0
    if age >= 50:
        age_factor = 1500
    elif age >= 40:
        age_factor = 800
    elif age >= 30:
        age_factor = 300

    # Smoker surcharge
    smoker_factor = 2000 if is_smoker else 0

    # Health condition surcharge
    health_factor = 1500 if has_health_condition else 0

    # Dependent surcharge (500 per dependent)
    dependent_factor = num_dependents * 500

    total = base + income_factor + age_factor + smoker_factor + health_factor + dependent_factor

    # Cap between reasonable bounds
    total = max(500, min(total, 30000))
    return round(total, 2)


def generate_explanation(risk_level, recommended_plan, age, monthly_income, is_smoker,
                          has_health_condition, num_dependents, estimated_premium):
    """
    Generates a human-readable explanation of the recommendation.
    """
    reasons = []

    if age >= 50:
        reasons.append(f"Your age ({age}) places you in a higher health risk category.")
    elif age < 25:
        reasons.append(f"As a young adult ({age}), you are beginning your financial protection journey.")

    if float(monthly_income) < 20000:
        reasons.append("Your income level suggests you need affordable coverage with maximum protection.")
    elif float(monthly_income) > 70000:
        reasons.append("Your income level allows for comprehensive coverage options.")

    if is_smoker:
        reasons.append("Smoking significantly increases health risks, leading to higher premiums.")

    if has_health_condition:
        reasons.append("Your existing health condition requires immediate health coverage.")

    if num_dependents >= 3:
        reasons.append(f"With {num_dependents} dependents, family protection is a priority.")
    elif num_dependents >= 1:
        reasons.append(f"You have {num_dependents} dependent(s) who need financial security.")

    risk_desc = {
        'Low': 'minimal financial and health risk factors',
        'Medium': 'moderate risk factors that need attention',
        'High': 'significant risk factors requiring comprehensive coverage'
    }[risk_level]

    explanation = (
        f"Based on your profile, you have been classified as <strong>{risk_level} Risk</strong> due to {risk_desc}. "
        f"We recommend <strong>{recommended_plan}</strong> as your primary coverage. "
    )

    if reasons:
        explanation += "Key factors in this recommendation: " + " ".join(reasons)

    explanation += (
        f" Your estimated monthly premium of <strong>BDT {estimated_premium:,.2f}</strong> has been calculated "
        f"based on your age, income, lifestyle, and dependents."
    )

    return explanation


def get_recommendation(form_data):
    """
    Master function: takes cleaned form data dict, returns full recommendation dict.
    """
    age = int(form_data['age'])
    monthly_income = float(form_data['monthly_income'])
    is_smoker = form_data['is_smoker'] == 'True'
    has_health_condition = form_data['has_health_condition'] == 'True'
    num_dependents = int(form_data['num_dependents'])

    score = calculate_risk_score(age, monthly_income, is_smoker, num_dependents, has_health_condition)
    risk_level = classify_risk(score)
    recommended_plan = recommend_plan(risk_level, age, num_dependents, has_health_condition, is_smoker, monthly_income)
    estimated_premium = estimate_premium(risk_level, monthly_income, age, is_smoker, has_health_condition, num_dependents)
    explanation = generate_explanation(risk_level, recommended_plan, age, monthly_income, is_smoker,
                                       has_health_condition, num_dependents, estimated_premium)

    return {
        'risk_level': risk_level,
        'risk_score': score,
        'recommended_plan': recommended_plan,
        'estimated_premium': estimated_premium,
        'explanation': explanation,
        'is_smoker': is_smoker,
        'has_health_condition': has_health_condition,
    }
