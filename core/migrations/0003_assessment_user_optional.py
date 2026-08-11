import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0002_insurance_catalog_and_assessments'),
    ]

    operations = [
        migrations.AlterField(
            model_name='insuranceassessment',
            name='user',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='assessments',
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
