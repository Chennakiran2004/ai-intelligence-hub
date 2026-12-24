import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='NewsArticle',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=500)),
                ('url', models.URLField(unique=True)),
                ('topic', models.CharField(max_length=255)),
                ('content', models.TextField(blank=True)),
                ('summary', models.TextField(blank=True)),
                ('key_takeaway', models.TextField(blank=True)),
                ('relevance_score', models.FloatField(default=0)),
                ('relevance_reason', models.TextField(blank=True)),
                ('verification_status', models.CharField(default='pending', max_length=50)),
                ('fact_check', models.JSONField(blank=True, default=list)),
                ('published_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.CreateModel(
            name='DailyDigest',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('digest_date', models.DateField(default=django.utils.timezone.localdate)),
                ('topics', models.JSONField(default=list)),
                ('content', models.TextField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='daily_digests', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['-digest_date'],
                'constraints': [models.UniqueConstraint(fields=('user', 'digest_date'), name='unique_user_daily_digest')],
            },
        ),
    ]
