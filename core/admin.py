from django.contrib import admin
from .models import InsuranceRecommendation


@admin.register(InsuranceRecommendation)
class InsuranceRecommendationAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'user', 'risk_level', 'recommended_plan', 'estimated_premium', 'created_at']
    list_filter = ['risk_level', 'recommended_plan', 'gender', 'is_smoker']
    search_fields = ['full_name', 'user__username', 'occupation']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
