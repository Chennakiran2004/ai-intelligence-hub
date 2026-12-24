from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("research", "0002_researchjob"),
    ]

    operations = [
        migrations.AddField(
            model_name="researchreport",
            name="fact_check",
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name="researchreport",
            name="images",
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name="researchreport",
            name="mode",
            field=models.CharField(default="deep", max_length=10),
        ),
    ]
