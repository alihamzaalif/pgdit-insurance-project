from django.db import models
from django.contrib.auth.models import User


class InsuranceRecommendation(models.Model):
    """
    Stores all insurance recommendation records for each user.
    Each record contains the user's personal/financial info
    and the system's computed recommendation.
    """

    # Risk level choices
    RISK_CHOICES = [
        ('Low', 'Low Risk'),
        ('Medium', 'Medium Risk'),
        ('High', 'High Risk'),
    ]

    # Insurance type choices
    PLAN_CHOICES = [
        ('Health Insurance', 'Health Insurance'),
        ('Life Insurance', 'Life Insurance'),
        ('Vehicle Insurance', 'Vehicle Insurance'),
        ('Family Insurance', 'Family Insurance'),
        ('Comprehensive Package', 'Comprehensive Package'),
    ]

    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')]
    MARITAL_CHOICES = [('Single', 'Single'), ('Married', 'Married'), ('Divorced', 'Divorced'), ('Widowed', 'Widowed')]

    # Relationship to Django's built-in User
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recommendations')

    # Personal information
    full_name = models.CharField(max_length=200)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    monthly_income = models.DecimalField(max_digits=12, decimal_places=2)
    occupation = models.CharField(max_length=100)
    marital_status = models.CharField(max_length=20, choices=MARITAL_CHOICES)
    num_dependents = models.PositiveIntegerField(default=0)
    is_smoker = models.BooleanField(default=False)
    has_health_condition = models.BooleanField(default=False)

    # Computed recommendation fields
    risk_level = models.CharField(max_length=10, choices=RISK_CHOICES)
    recommended_plan = models.CharField(max_length=50, choices=PLAN_CHOICES)
    estimated_premium = models.DecimalField(max_digits=10, decimal_places=2)
    explanation = models.TextField(blank=True)

    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']  # Latest first

    def __str__(self):
        return f"{self.full_name} - {self.recommended_plan} ({self.risk_level})"
