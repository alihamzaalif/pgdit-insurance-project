from django.db import models
from django.contrib.auth.models import User


class InsuranceCompany(models.Model):
    """Insurance provider (e.g. Delta Life, Green Delta)."""

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'name']
        verbose_name_plural = 'Insurance companies'

    def __str__(self):
        return self.name


class InsuranceProduct(models.Model):
    """A specific product offered by a company."""

    PRODUCT_TYPES = [
        ('health', 'Health Insurance'),
        ('life', 'Life Insurance'),
        ('family', 'Family Insurance'),
        ('vehicle', 'Vehicle / Car Insurance'),
        ('business', 'Business Insurance'),
        ('comprehensive', 'Comprehensive Package'),
    ]

    ASSESSMENT_CATEGORIES = [
        ('personal', 'Personal'),
        ('car', 'Car'),
        ('business', 'Business'),
    ]

    company = models.ForeignKey(
        InsuranceCompany, on_delete=models.CASCADE, related_name='products'
    )
    product_type = models.CharField(max_length=20, choices=PRODUCT_TYPES)
    assessment_category = models.CharField(
        max_length=20,
        choices=ASSESSMENT_CATEGORIES,
        help_text='Which assessment form type shows this product.',
    )
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    product_class = models.CharField(max_length=50, blank=True, help_text='e.g. motor, marine_cargo, term_assurance, endowment, etc.')
    premium_rule = models.CharField(max_length=50, blank=True, help_text='e.g. tariff_lookup_required, quote_required, etc.')
    source_url = models.URLField(max_length=500, blank=True, help_text='Product calculator or info page URL.')

    class Meta:
        ordering = ['company__display_order', 'name']
        unique_together = [['company', 'name']]

    def __str__(self):
        return f'{self.company.name} — {self.name}'


class ProductPricing(models.Model):
    """Admin-editable premium numbers for each product."""

    product = models.OneToOneField(
        InsuranceProduct, on_delete=models.CASCADE, related_name='pricing'
    )

    base_premium_low = models.DecimalField(max_digits=10, decimal_places=2, default=1500)
    base_premium_medium = models.DecimalField(max_digits=10, decimal_places=2, default=3000)
    base_premium_high = models.DecimalField(max_digits=10, decimal_places=2, default=5500)

    income_factor_percent = models.DecimalField(
        max_digits=6, decimal_places=4, default=0.0050,
        help_text='Multiplier on monthly income (0.005 = 0.5%).',
    )
    age_surcharge_30 = models.DecimalField(max_digits=10, decimal_places=2, default=300)
    age_surcharge_40 = models.DecimalField(max_digits=10, decimal_places=2, default=800)
    age_surcharge_50 = models.DecimalField(max_digits=10, decimal_places=2, default=1500)
    smoker_surcharge = models.DecimalField(max_digits=10, decimal_places=2, default=2000)
    health_condition_surcharge = models.DecimalField(max_digits=10, decimal_places=2, default=1500)
    dependent_surcharge = models.DecimalField(max_digits=10, decimal_places=2, default=500)

    min_premium = models.DecimalField(max_digits=10, decimal_places=2, default=500)
    max_premium = models.DecimalField(max_digits=10, decimal_places=2, default=30000)

    vehicle_year_surcharge = models.DecimalField(
        max_digits=10, decimal_places=2, default=200,
        help_text='Added per year the vehicle is older than 5 years.',
    )
    vehicle_suv_multiplier = models.DecimalField(
        max_digits=5, decimal_places=2, default=1.15,
        help_text='Multiplier for SUV / pickup.',
    )
    vehicle_commercial_multiplier = models.DecimalField(
        max_digits=5, decimal_places=2, default=1.35,
        help_text='Multiplier for commercial vehicles.',
    )

    revenue_factor_percent = models.DecimalField(
        max_digits=6, decimal_places=4, default=0.0030,
        help_text='Multiplier on annual revenue for business products.',
    )
    employee_surcharge = models.DecimalField(
        max_digits=10, decimal_places=2, default=400,
        help_text='Per employee surcharge for business products.',
    )
    high_risk_industry_surcharge = models.DecimalField(
        max_digits=10, decimal_places=2, default=2500,
        help_text='Flat surcharge for construction, transport, etc.',
    )

    class Meta:
        verbose_name = 'Product pricing'
        verbose_name_plural = 'Product pricing'

    def __str__(self):
        return f'Pricing: {self.product}'


class InsuranceAssessment(models.Model):
    """One form submission — may produce multiple company quotes."""

    CATEGORY_CHOICES = [
        ('personal', 'Personal Insurance'),
        ('car', 'Car Insurance'),
        ('business', 'Business Insurance'),
    ]

    RISK_CHOICES = [
        ('Low', 'Low Risk'),
        ('Medium', 'Medium Risk'),
        ('High', 'High Risk'),
    ]

    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')]
    MARITAL_CHOICES = [
        ('Single', 'Single'), ('Married', 'Married'),
        ('Divorced', 'Divorced'), ('Widowed', 'Widowed'),
    ]
    VEHICLE_TYPE_CHOICES = [
        ('sedan', 'Sedan / Hatchback'),
        ('suv', 'SUV / Pickup'),
        ('commercial', 'Commercial / Truck'),
        ('motorcycle', 'Motorcycle'),
    ]
    BUSINESS_TYPE_CHOICES = [
        ('retail', 'Retail / Shop'),
        ('office', 'Office / Professional'),
        ('manufacturing', 'Manufacturing'),
        ('construction', 'Construction'),
        ('transport', 'Transport / Logistics'),
        ('hospitality', 'Hospitality / Restaurant'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='assessments',
        null=True, blank=True,
    )
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)

    full_name = models.CharField(max_length=200)
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    monthly_income = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    occupation = models.CharField(max_length=100, blank=True)
    marital_status = models.CharField(max_length=20, choices=MARITAL_CHOICES, blank=True)
    num_dependents = models.PositiveIntegerField(default=0)
    is_smoker = models.BooleanField(default=False)
    has_health_condition = models.BooleanField(default=False)

    vehicle_make = models.CharField(max_length=100, blank=True)
    vehicle_year = models.PositiveIntegerField(null=True, blank=True)
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPE_CHOICES, blank=True)

    business_name = models.CharField(max_length=200, blank=True)
    business_type = models.CharField(max_length=20, choices=BUSINESS_TYPE_CHOICES, blank=True)
    annual_revenue = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    num_employees = models.PositiveIntegerField(default=0)

    # New inputs for Premium Calculator
    sum_assured = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    policy_term_years = models.PositiveIntegerField(null=True, blank=True)
    payment_mode = models.CharField(max_length=30, blank=True)
    plan_code = models.CharField(max_length=100, blank=True)
    riders = models.CharField(max_length=255, blank=True)
    c_and_f_value = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    cargo_type = models.CharField(max_length=100, blank=True)
    coverage_type = models.CharField(max_length=100, blank=True)

    risk_level = models.CharField(max_length=10, choices=RISK_CHOICES)
    risk_score = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.full_name} — {self.get_category_display()} ({self.created_at:%Y-%m-%d})'

    @property
    def best_quote(self):
        # Prefer quotes with is_recommended=True, then quotes that have a valid premium sorted lowest to highest.
        return (
            self.quotes.filter(is_recommended=True).first()
            or self.quotes.exclude(estimated_premium__isnull=True).order_by('estimated_premium').first()
            or self.quotes.order_by('id').first()
        )


class InsuranceQuote(models.Model):
    """One company's quote for an assessment."""

    assessment = models.ForeignKey(
        InsuranceAssessment, on_delete=models.CASCADE, related_name='quotes'
    )
    company = models.ForeignKey(InsuranceCompany, on_delete=models.PROTECT)
    product = models.ForeignKey(InsuranceProduct, on_delete=models.PROTECT)
    risk_level = models.CharField(max_length=10, choices=InsuranceAssessment.RISK_CHOICES)
    estimated_premium = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    explanation = models.TextField(blank=True)
    is_recommended = models.BooleanField(default=False)
    rank = models.PositiveIntegerField(default=0)

    # Breakdown components for auditing and exact tracking
    net_premium = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    vat_rate = models.DecimalField(max_digits=5, decimal_places=4, default=0.15)
    vat_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    stamp_duty = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    gross_premium = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=50, blank=True)
    source_url = models.URLField(max_length=500, blank=True)

    class Meta:
        ordering = ['rank', 'estimated_premium']

    def __str__(self):
        return f'{self.company.name} — {self.product.name} (৳{self.estimated_premium})'


# Legacy model — kept for existing DB rows; new flow uses Assessment + Quote.
class InsuranceRecommendation(models.Model):
    RISK_CHOICES = [
        ('Low', 'Low Risk'),
        ('Medium', 'Medium Risk'),
        ('High', 'High Risk'),
    ]
    PLAN_CHOICES = [
        ('Health Insurance', 'Health Insurance'),
        ('Life Insurance', 'Life Insurance'),
        ('Vehicle Insurance', 'Vehicle Insurance'),
        ('Family Insurance', 'Family Insurance'),
        ('Comprehensive Package', 'Comprehensive Package'),
    ]
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')]
    MARITAL_CHOICES = [
        ('Single', 'Single'), ('Married', 'Married'),
        ('Divorced', 'Divorced'), ('Widowed', 'Widowed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recommendations')
    full_name = models.CharField(max_length=200)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    monthly_income = models.DecimalField(max_digits=12, decimal_places=2)
    occupation = models.CharField(max_length=100)
    marital_status = models.CharField(max_length=20, choices=MARITAL_CHOICES)
    num_dependents = models.PositiveIntegerField(default=0)
    is_smoker = models.BooleanField(default=False)
    has_health_condition = models.BooleanField(default=False)
    risk_level = models.CharField(max_length=10, choices=RISK_CHOICES)
    recommended_plan = models.CharField(max_length=50, choices=PLAN_CHOICES)
    estimated_premium = models.DecimalField(max_digits=10, decimal_places=2)
    explanation = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.full_name} - {self.recommended_plan} ({self.risk_level})'
