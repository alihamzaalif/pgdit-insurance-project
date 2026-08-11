from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class InsuranceAssessmentForm(forms.Form):
    """Assessment form with personal, car, and business sections."""

    CATEGORY_CHOICES = [
        ('personal', 'Personal Insurance'),
        ('car', 'Car Insurance'),
        ('business', 'Business Insurance'),
    ]
    GENDER_CHOICES = [
        ('', 'Select Gender'), ('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other'),
    ]
    MARITAL_CHOICES = [
        ('', 'Select Status'),
        ('Single', 'Single'), ('Married', 'Married'),
        ('Divorced', 'Divorced'), ('Widowed', 'Widowed'),
    ]
    SMOKER_CHOICES = [('False', 'No'), ('True', 'Yes')]
    HEALTH_CHOICES = [('False', 'No'), ('True', 'Yes')]
    VEHICLE_TYPE_CHOICES = [
        ('', 'Select vehicle type'),
        ('sedan', 'Sedan / Hatchback'),
        ('suv', 'SUV / Pickup'),
        ('commercial', 'Commercial / Truck'),
        ('motorcycle', 'Motorcycle'),
    ]
    BUSINESS_TYPE_CHOICES = [
        ('', 'Select business type'),
        ('retail', 'Retail / Shop'),
        ('office', 'Office / Professional'),
        ('manufacturing', 'Manufacturing'),
        ('construction', 'Construction'),
        ('transport', 'Transport / Logistics'),
        ('hospitality', 'Hospitality / Restaurant'),
        ('other', 'Other'),
    ]

    category = forms.ChoiceField(
        choices=CATEGORY_CHOICES,
        widget=forms.RadioSelect,
        label='What type of insurance do you need?',
    )
    full_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your full name'}),
    )

    age = forms.IntegerField(
        required=False,
        min_value=18,
        max_value=80,
        widget=forms.NumberInput(attrs={'placeholder': 'Age (18–80)'}),
    )
    gender = forms.ChoiceField(required=False, choices=GENDER_CHOICES)
    monthly_income = forms.DecimalField(
        required=False,
        max_digits=12,
        decimal_places=2,
        min_value=0,
        widget=forms.NumberInput(attrs={'placeholder': 'Monthly income in BDT'}),
    )
    occupation = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Teacher, Engineer'}),
    )
    marital_status = forms.ChoiceField(required=False, choices=MARITAL_CHOICES)
    num_dependents = forms.IntegerField(
        required=False,
        min_value=0,
        max_value=15,
        initial=0,
        widget=forms.NumberInput(attrs={'placeholder': '0'}),
    )
    is_smoker = forms.ChoiceField(
        required=False,
        choices=SMOKER_CHOICES,
        widget=forms.RadioSelect,
        label='Do you smoke?',
    )
    has_health_condition = forms.ChoiceField(
        required=False,
        choices=HEALTH_CHOICES,
        widget=forms.RadioSelect,
        label='Existing health condition?',
    )

    vehicle_make = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Toyota Corolla'}),
    )
    vehicle_year = forms.IntegerField(
        required=False,
        min_value=1990,
        max_value=2030,
        widget=forms.NumberInput(attrs={'placeholder': 'e.g. 2018'}),
    )
    vehicle_type = forms.ChoiceField(required=False, choices=VEHICLE_TYPE_CHOICES)

    business_name = forms.CharField(
        required=False,
        max_length=200,
        widget=forms.TextInput(attrs={'placeholder': 'Registered business name'}),
    )
    business_type = forms.ChoiceField(required=False, choices=BUSINESS_TYPE_CHOICES)
    annual_revenue = forms.DecimalField(
        required=False,
        max_digits=14,
        decimal_places=2,
        min_value=0,
        widget=forms.NumberInput(attrs={'placeholder': 'Annual revenue in BDT'}),
    )
    num_employees = forms.IntegerField(
        required=False,
        min_value=0,
        max_value=5000,
        initial=0,
        widget=forms.NumberInput(attrs={'placeholder': '0'}),
    )

    # Life Insurance specific fields
    sum_assured = forms.DecimalField(
        required=False,
        max_digits=14,
        decimal_places=2,
        min_value=0,
        widget=forms.NumberInput(attrs={'placeholder': 'Sum Assured in BDT (e.g. 1000000)'}),
    )
    policy_term_years = forms.IntegerField(
        required=False,
        min_value=1,
        max_value=50,
        widget=forms.NumberInput(attrs={'placeholder': 'Term (e.g. 20)'}),
    )
    payment_mode = forms.ChoiceField(
        required=False,
        choices=[('', 'Select Payment Mode'), ('Monthly', 'Monthly'), ('Yearly', 'Yearly'), ('Single', 'Single')],
    )
    plan_code = forms.ChoiceField(
        required=False,
        choices=[
            ('', 'Select Plan Type'),
            ('without_profit_term_cover', 'Term Assurance (Without Profit)'),
            ('with_profit_endowment', 'With-Profit Endowment Plan'),
        ],
    )
    riders = forms.CharField(
        required=False,
        max_length=255,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Critical Illness, Hospital Care'}),
    )

    # Marine/Cargo specific fields
    c_and_f_value = forms.DecimalField(
        required=False,
        max_digits=14,
        decimal_places=2,
        min_value=0,
        widget=forms.NumberInput(attrs={'placeholder': 'C&F Value (e.g. 500000)'}),
    )
    cargo_type = forms.CharField(
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Garments, Electronics'}),
    )

    def clean(self):
        cleaned = super().clean()
        category = cleaned.get('category')

        if category == 'personal':
            required = [
                'age', 'gender', 'monthly_income', 'occupation', 'marital_status',
                'num_dependents', 'is_smoker', 'has_health_condition',
            ]
            for field in required:
                if cleaned.get(field) in (None, ''):
                    self.add_error(field, 'This field is required for personal insurance.')
            
            # Conditionally require sum_assured, term, etc., if plan_code is selected
            plan_code = cleaned.get('plan_code')
            if plan_code:
                for field in ('sum_assured', 'policy_term_years', 'payment_mode'):
                    if cleaned.get(field) in (None, ''):
                        self.add_error(field, f'This field is required for Life/Term plans.')

        elif category == 'car':
            for field in ('age', 'monthly_income', 'vehicle_make', 'vehicle_year', 'vehicle_type'):
                if cleaned.get(field) in (None, ''):
                    self.add_error(field, 'This field is required for car insurance.')
        elif category == 'business':
            # Check if it's Marine Cargo or General Business
            c_and_f = cleaned.get('c_and_f_value')
            if c_and_f:
                # If they filled C&F, it is Marine. Let's make cargo_type required.
                if not cleaned.get('cargo_type'):
                    self.add_error('cargo_type', 'Cargo type is required for Marine insurance.')
                # We can skip regular business requirements since it's marine.
            else:
                # Regular business requirements
                for field in ('business_name', 'business_type', 'annual_revenue', 'num_employees'):
                    if cleaned.get(field) in (None, ''):
                        self.add_error(field, 'This field is required for business insurance.')

        return cleaned


class UserRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={'placeholder': 'First Name'}))
    last_name = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={'placeholder': 'Last Name'}))
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'placeholder': 'Email Address'}))

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('first_name', 'last_name', 'email')


# Backward-compatible alias
InsuranceForm = InsuranceAssessmentForm
