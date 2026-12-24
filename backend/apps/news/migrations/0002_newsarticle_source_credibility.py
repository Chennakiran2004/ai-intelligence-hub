from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('news', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='newsarticle',
            name='source_credibility',
            field=models.JSONField(blank=True, default=dict),
        ),
    ]
