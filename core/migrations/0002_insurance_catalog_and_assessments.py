# Generated manually for multi-company insurance feature

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='InsuranceCompany',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=200)),
                ('slug', models.SlugField(max_length=100, unique=True)),
                ('description', models.TextField(blank=True)),
                ('is_active', models.BooleanField(default=True)),
                ('display_order', models.PositiveIntegerField(default=0)),
            ],
            options={
                'verbose_name_plural': 'Insurance companies',
                'ordering': ['display_order', 'name'],
            },
        ),
        migrations.CreateModel(
            name='InsuranceAssessment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('category', models.CharField(choices=[('personal', 'Personal Insurance'), ('car', 'Car Insurance'), ('business', 'Business Insurance')], max_length=20)),
                ('full_name', models.CharField(max_length=200)),
                ('age', models.PositiveIntegerField(blank=True, null=True)),
                ('gender', models.CharField(blank=True, choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')], max_length=10)),
                ('monthly_income', models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True)),
                ('occupation', models.CharField(blank=True, max_length=100)),
                ('marital_status', models.CharField(blank=True, choices=[('Single', 'Single'), ('Married', 'Married'), ('Divorced', 'Divorced'), ('Widowed', 'Widowed')], max_length=20)),
                ('num_dependents', models.PositiveIntegerField(default=0)),
                ('is_smoker', models.BooleanField(default=False)),
                ('has_health_condition', models.BooleanField(default=False)),
                ('vehicle_make', models.CharField(blank=True, max_length=100)),
                ('vehicle_year', models.PositiveIntegerField(blank=True, null=True)),
                ('vehicle_type', models.CharField(blank=True, choices=[('sedan', 'Sedan / Hatchback'), ('suv', 'SUV / Pickup'), ('commercial', 'Commercial / Truck'), ('motorcycle', 'Motorcycle')], max_length=20)),
                ('business_name', models.CharField(blank=True, max_length=200)),
                ('business_type', models.CharField(blank=True, choices=[('retail', 'Retail / Shop'), ('office', 'Office / Professional'), ('manufacturing', 'Manufacturing'), ('construction', 'Construction'), ('transport', 'Transport / Logistics'), ('hospitality', 'Hospitality / Restaurant'), ('other', 'Other')], max_length=20)),
                ('annual_revenue', models.DecimalField(blank=True, decimal_places=2, max_digits=14, null=True)),
                ('num_employees', models.PositiveIntegerField(default=0)),
                ('risk_level', models.CharField(choices=[('Low', 'Low Risk'), ('Medium', 'Medium Risk'), ('High', 'High Risk')], max_length=10)),
                ('risk_score', models.PositiveIntegerField(default=0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='assessments', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='InsuranceProduct',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('product_type', models.CharField(choices=[('health', 'Health Insurance'), ('life', 'Life Insurance'), ('family', 'Family Insurance'), ('vehicle', 'Vehicle / Car Insurance'), ('business', 'Business Insurance'), ('comprehensive', 'Comprehensive Package')], max_length=20)),
                ('assessment_category', models.CharField(choices=[('personal', 'Personal'), ('car', 'Car'), ('business', 'Business')], help_text='Which assessment form type shows this product.', max_length=20)),
                ('name', models.CharField(max_length=200)),
                ('description', models.TextField(blank=True)),
                ('is_active', models.BooleanField(default=True)),
                ('company', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='products', to='core.insurancecompany')),
            ],
            options={
                'ordering': ['company__display_order', 'name'],
                'unique_together': {('company', 'name')},
            },
        ),
        migrations.CreateModel(
            name='ProductPricing',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('base_premium_low', models.DecimalField(decimal_places=2, default=1500, max_digits=10)),
                ('base_premium_medium', models.DecimalField(decimal_places=2, default=3000, max_digits=10)),
                ('base_premium_high', models.DecimalField(decimal_places=2, default=5500, max_digits=10)),
                ('income_factor_percent', models.DecimalField(decimal_places=4, default=0.005, help_text='Multiplier on monthly income (0.005 = 0.5%).', max_digits=6)),
                ('age_surcharge_30', models.DecimalField(decimal_places=2, default=300, max_digits=10)),
                ('age_surcharge_40', models.DecimalField(decimal_places=2, default=800, max_digits=10)),
                ('age_surcharge_50', models.DecimalField(decimal_places=2, default=1500, max_digits=10)),
                ('smoker_surcharge', models.DecimalField(decimal_places=2, default=2000, max_digits=10)),
                ('health_condition_surcharge', models.DecimalField(decimal_places=2, default=1500, max_digits=10)),
                ('dependent_surcharge', models.DecimalField(decimal_places=2, default=500, max_digits=10)),
                ('min_premium', models.DecimalField(decimal_places=2, default=500, max_digits=10)),
                ('max_premium', models.DecimalField(decimal_places=2, default=30000, max_digits=10)),
                ('vehicle_year_surcharge', models.DecimalField(decimal_places=2, default=200, help_text='Added per year the vehicle is older than 5 years.', max_digits=10)),
                ('vehicle_suv_multiplier', models.DecimalField(decimal_places=2, default=1.15, help_text='Multiplier for SUV / pickup.', max_digits=5)),
                ('vehicle_commercial_multiplier', models.DecimalField(decimal_places=2, default=1.35, help_text='Multiplier for commercial vehicles.', max_digits=5)),
                ('revenue_factor_percent', models.DecimalField(decimal_places=4, default=0.003, help_text='Multiplier on annual revenue for business products.', max_digits=6)),
                ('employee_surcharge', models.DecimalField(decimal_places=2, default=400, help_text='Per employee surcharge for business products.', max_digits=10)),
                ('high_risk_industry_surcharge', models.DecimalField(decimal_places=2, default=2500, help_text='Flat surcharge for construction, transport, etc.', max_digits=10)),
                ('product', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='pricing', to='core.insuranceproduct')),
            ],
            options={
                'verbose_name': 'Product pricing',
                'verbose_name_plural': 'Product pricing',
            },
        ),
        migrations.CreateModel(
            name='InsuranceQuote',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('risk_level', models.CharField(choices=[('Low', 'Low Risk'), ('Medium', 'Medium Risk'), ('High', 'High Risk')], max_length=10)),
                ('estimated_premium', models.DecimalField(decimal_places=2, max_digits=10)),
                ('explanation', models.TextField(blank=True)),
                ('is_recommended', models.BooleanField(default=False)),
                ('rank', models.PositiveIntegerField(default=0)),
                ('assessment', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='quotes', to='core.insuranceassessment')),
                ('company', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='core.insurancecompany')),
                ('product', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, to='core.insuranceproduct')),
            ],
            options={
                'ordering': ['rank', 'estimated_premium'],
            },
        ),
    ]
