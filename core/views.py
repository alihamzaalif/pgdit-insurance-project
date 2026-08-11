from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from decimal import Decimal

from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from .forms import InsuranceAssessmentForm, UserRegistrationForm
from .models import InsuranceAssessment, InsuranceQuote
from .recommendation_engine import generate_quotes_for_assessment, _bool_choice


def home(request):
    return render(request, 'core/home.html')


def recommendation_form(request):
    if request.method == 'POST':
        form = InsuranceAssessmentForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            category = data['category']

            result = generate_quotes_for_assessment(category, data)
            if not result['quotes']:
                messages.error(
                    request,
                    'No active insurance products found for this category. '
                    'Ask an admin to add companies and products, or run: wsl .venv/bin/python manage.py seed_insurance',
                )
                return render(request, 'core/form.html', {'form': form})

            assessment = InsuranceAssessment.objects.create(
                user=request.user if request.user.is_authenticated else None,
                category=category,
                full_name=data['full_name'],
                age=data.get('age'),
                gender=data.get('gender') or '',
                monthly_income=data.get('monthly_income'),
                occupation=data.get('occupation') or '',
                marital_status=data.get('marital_status') or '',
                num_dependents=data.get('num_dependents') or 0,
                is_smoker=_bool_choice(data.get('is_smoker')),
                has_health_condition=_bool_choice(data.get('has_health_condition')),
                vehicle_make=data.get('vehicle_make') or '',
                vehicle_year=data.get('vehicle_year'),
                vehicle_type=data.get('vehicle_type') or '',
                business_name=data.get('business_name') or '',
                business_type=data.get('business_type') or '',
                annual_revenue=data.get('annual_revenue'),
                num_employees=data.get('num_employees') or 0,
                
                # New inputs
                sum_assured=data.get('sum_assured'),
                policy_term_years=data.get('policy_term_years'),
                payment_mode=data.get('payment_mode') or '',
                plan_code=data.get('plan_code') or '',
                riders=data.get('riders') or '',
                c_and_f_value=data.get('c_and_f_value'),
                cargo_type=data.get('cargo_type') or '',
                coverage_type=data.get('coverage_type') or '',
                
                risk_level=result['risk_level'],
                risk_score=result['risk_score'],
            )

            for q in result['quotes']:
                InsuranceQuote.objects.create(
                    assessment=assessment,
                    company=q['company'],
                    product=q['product'],
                    risk_level=q['risk_level'],
                    estimated_premium=Decimal(str(q['estimated_premium'])) if q['estimated_premium'] is not None else None,
                    explanation=q['explanation'],
                    is_recommended=q['is_recommended'],
                    rank=q['rank'],
                    
                    # Breakdown variables
                    net_premium=Decimal(str(q['net_premium'])) if q['net_premium'] is not None else None,
                    vat_rate=Decimal(str(q['vat_rate'])) if q['vat_rate'] is not None else Decimal('0.15'),
                    vat_amount=Decimal(str(q['vat_amount'])) if q['vat_amount'] is not None else None,
                    stamp_duty=Decimal(str(q['stamp_duty'])) if q['stamp_duty'] is not None else None,
                    gross_premium=Decimal(str(q['gross_premium'])) if q['gross_premium'] is not None else None,
                    status=q['status'],
                    source_url=q['source_url'],
                )

            messages.success(
                request,
                f'Found {len(result["quotes"])} quote(s) from different insurers.',
            )
            return redirect('result', pk=assessment.pk)
        messages.error(request, 'Please fill in all required fields correctly.')
    else:
        form = InsuranceAssessmentForm()

    return render(request, 'core/form.html', {'form': form})


def result_view(request, pk):
    assessment = get_object_or_404(InsuranceAssessment, pk=pk)
    quotes = assessment.quotes.select_related('company', 'product').all()
    best = assessment.best_quote
    return render(request, 'core/result.html', {
        'assessment': assessment,
        'quotes': quotes,
        'best': best,
    })


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to ShieldSure, {user.first_name or user.username}!")
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
    else:
        form = AuthenticationForm()
    return render(request, 'core/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


@login_required
def dashboard_view(request):
    assessments = request.user.assessments.all().prefetch_related('quotes')
    return render(request, 'core/dashboard.html', {'assessments': assessments})
