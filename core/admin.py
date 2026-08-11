from django.contrib import admin

from .models import (
    InsuranceCompany,
    InsuranceProduct,
    ProductPricing,
    InsuranceAssessment,
    InsuranceQuote,
    InsuranceRecommendation,
)


class ProductPricingInline(admin.StackedInline):
    model = ProductPricing
    extra = 0
    fieldsets = (
        ('Base premium by risk (BDT / month)', {
            'fields': (
                'base_premium_low', 'base_premium_medium', 'base_premium_high',
                'min_premium', 'max_premium',
            ),
        }),
        ('Personal insurance factors', {
            'fields': (
                'income_factor_percent', 'age_surcharge_30', 'age_surcharge_40',
                'age_surcharge_50', 'smoker_surcharge', 'health_condition_surcharge',
                'dependent_surcharge',
            ),
        }),
        ('Car insurance factors', {
            'fields': (
                'vehicle_year_surcharge', 'vehicle_suv_multiplier',
                'vehicle_commercial_multiplier',
            ),
        }),
        ('Business insurance factors', {
            'fields': (
                'revenue_factor_percent', 'employee_surcharge',
                'high_risk_industry_surcharge',
            ),
        }),
    )


@admin.register(InsuranceCompany)
class InsuranceCompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active', 'display_order']
    list_filter = ['is_active']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(InsuranceProduct)
class InsuranceProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'company', 'product_type', 'assessment_category', 'is_active']
    list_filter = ['assessment_category', 'product_type', 'is_active', 'company']
    search_fields = ['name', 'company__name']
    inlines = [ProductPricingInline]


@admin.register(ProductPricing)
class ProductPricingAdmin(admin.ModelAdmin):
    list_display = ['product', 'base_premium_low', 'base_premium_medium', 'base_premium_high']
    search_fields = ['product__name', 'product__company__name']


class InsuranceQuoteInline(admin.TabularInline):
    model = InsuranceQuote
    extra = 0
    readonly_fields = ['company', 'product', 'risk_level', 'estimated_premium', 'is_recommended', 'rank']
    can_delete = False


@admin.register(InsuranceAssessment)
class InsuranceAssessmentAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'user', 'category', 'risk_level', 'created_at']
    list_filter = ['category', 'risk_level', 'created_at']
    search_fields = ['full_name', 'user__username']
    readonly_fields = ['created_at', 'risk_score']
    inlines = [InsuranceQuoteInline]


@admin.register(InsuranceQuote)
class InsuranceQuoteAdmin(admin.ModelAdmin):
    list_display = ['assessment', 'company', 'product', 'estimated_premium', 'is_recommended']
    list_filter = ['is_recommended', 'company', 'risk_level']


@admin.register(InsuranceRecommendation)
class InsuranceRecommendationAdmin(admin.ModelAdmin):
    list_display = [
        'full_name', 'user', 'risk_level', 'recommended_plan',
        'estimated_premium', 'created_at',
    ]
    list_filter = ['risk_level', 'recommended_plan', 'gender', 'is_smoker']
    search_fields = ['full_name', 'user__username', 'occupation']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
