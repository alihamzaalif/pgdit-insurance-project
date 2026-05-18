from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Avg, Count
from decimal import Decimal

from .forms import RegisterForm, InsuranceForm
from .models import InsuranceRecommendation
from .recommendation_engine import get_recommendation


# ─────────────────────────────────────────
# HOME
# ─────────────────────────────────────────
def home(request):
    """Public landing page."""
    return render(request, 'core/home.html')


# ─────────────────────────────────────────
# AUTHENTICATION
# ─────────────────────────────────────────
def register_view(request):
    """User registration page."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account has been created.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegisterForm()

    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    """User login page."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()

    return render(request, 'core/login.html', {'form': form})


def logout_view(request):
    """Log out and redirect to home."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


# ─────────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────────
@login_required
def dashboard(request):
    """
    User dashboard showing stats and recent recommendations.
    @login_required ensures only authenticated users can access.
    """
    user_recs = InsuranceRecommendation.objects.filter(user=request.user)

    # Statistics
    total_recs = user_recs.count()
    avg_premium = user_recs.aggregate(avg=Avg('estimated_premium'))['avg'] or 0
    latest_rec = user_recs.first()

    # Most recommended plan
    plan_counts = user_recs.values('recommended_plan').annotate(count=Count('id')).order_by('-count')
    top_plan = plan_counts.first()['recommended_plan'] if plan_counts.exists() else 'N/A'

    # Risk distribution for chart
    risk_data = {
        'Low': user_recs.filter(risk_level='Low').count(),
        'Medium': user_recs.filter(risk_level='Medium').count(),
        'High': user_recs.filter(risk_level='High').count(),
    }

    # Recent 5 recommendations
    recent_recs = user_recs[:5]

    context = {
        'total_recs': total_recs,
        'avg_premium': round(avg_premium, 2),
        'top_plan': top_plan,
        'latest_rec': latest_rec,
        'recent_recs': recent_recs,
        'risk_data': risk_data,
    }
    return render(request, 'core/dashboard.html', context)


# ─────────────────────────────────────────
# INSURANCE FORM & RECOMMENDATION
# ─────────────────────────────────────────
@login_required
def recommendation_form(request):
    """
    Displays the insurance input form and processes the submission.
    On POST: runs the recommendation engine and saves the result.
    """
    if request.method == 'POST':
        form = InsuranceForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data

            # Run the recommendation engine
            result = get_recommendation(data)

            # Save to database
            rec = InsuranceRecommendation.objects.create(
                user=request.user,
                full_name=data['full_name'],
                age=data['age'],
                gender=data['gender'],
                monthly_income=data['monthly_income'],
                occupation=data['occupation'],
                marital_status=data['marital_status'],
                num_dependents=data['num_dependents'],
                is_smoker=result['is_smoker'],
                has_health_condition=result['has_health_condition'],
                risk_level=result['risk_level'],
                recommended_plan=result['recommended_plan'],
                estimated_premium=Decimal(str(result['estimated_premium'])),
                explanation=result['explanation'],
            )

            messages.success(request, 'Your insurance recommendation has been generated!')
            return redirect('result', pk=rec.pk)
        else:
            messages.error(request, 'Please fill in all fields correctly.')
    else:
        form = InsuranceForm()

    return render(request, 'core/form.html', {'form': form})


@login_required
def result_view(request, pk):
    """
    Displays the recommendation result page.
    Only the owner can view their own results.
    """
    rec = get_object_or_404(InsuranceRecommendation, pk=pk, user=request.user)
    return render(request, 'core/result.html', {'rec': rec})


# ─────────────────────────────────────────
# HISTORY
# ─────────────────────────────────────────
@login_required
def history(request):
    """Displays all previous recommendations for the logged-in user."""
    recommendations = InsuranceRecommendation.objects.filter(user=request.user)

    # Sorting
    sort = request.GET.get('sort', '-created_at')
    if sort in ['created_at', '-created_at', 'estimated_premium', '-estimated_premium', 'risk_level']:
        recommendations = recommendations.order_by(sort)
    else:
        recommendations = recommendations.order_by('-created_at')

    context = {
        'recommendations': recommendations,
        'current_sort': sort,
    }
    return render(request, 'core/history.html', context)
