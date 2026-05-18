from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class RegisterForm(UserCreationForm):
    """Custom registration form with email field."""
    email = forms.EmailField(required=True, help_text='Required. Enter a valid email address.')

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class InsuranceForm(forms.Form):
    """Form for collecting user data to generate insurance recommendation."""

    GENDER_CHOICES = [('', 'Select Gender'), ('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')]
    MARITAL_CHOICES = [('', 'Select Status'), ('Single', 'Single'), ('Married', 'Married'), ('Divorced', 'Divorced'), ('Widowed', 'Widowed')]
    SMOKER_CHOICES = [('False', 'No'), ('True', 'Yes')]
    HEALTH_CHOICES = [('False', 'No'), ('True', 'Yes')]

    full_name = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your full name'})
    )
    age = forms.IntegerField(
        min_value=18, max_value=80,
        widget=forms.NumberInput(attrs={'placeholder': 'Age (18-80)'})
    )
    gender = forms.ChoiceField(choices=GENDER_CHOICES)
    monthly_income = forms.DecimalField(
        max_digits=12, decimal_places=2, min_value=0,
        widget=forms.NumberInput(attrs={'placeholder': 'Monthly income in BDT/USD'})
    )
    occupation = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'placeholder': 'e.g., Teacher, Engineer, Driver'})
    )
    marital_status = forms.ChoiceField(choices=MARITAL_CHOICES)
    num_dependents = forms.IntegerField(
        min_value=0, max_value=15,
        widget=forms.NumberInput(attrs={'placeholder': 'Number of dependents'})
    )
    is_smoker = forms.ChoiceField(
        choices=SMOKER_CHOICES,
        widget=forms.RadioSelect,
        label='Do you smoke?'
    )
    has_health_condition = forms.ChoiceField(
        choices=HEALTH_CHOICES,
        widget=forms.RadioSelect,
        label='Do you have an existing health condition?'
    )
