import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def link_existing_topics(apps, schema_editor):
    NewsArticle = apps.get_model("news", "NewsArticle")
    ArticleTopic = apps.get_model("news", "ArticleTopic")
    rows = NewsArticle.objects.exclude(topic="").values_list("pk", "topic")
    ArticleTopic.objects.bulk_create(
        [ArticleTopic(article_id=pk, topic=topic) for pk, topic in rows], ignore_conflicts=True, batch_size=500
    )


class Migration(migrations.Migration):

    dependencies = [
        ("news", "0003_newsgenerationjob"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="newsarticle",
            name="image_url",
            field=models.URLField(blank=True, max_length=1000),
        ),
        migrations.AlterField(
            model_name="newsarticle",
            name="url",
            field=models.URLField(max_length=1000, unique=True),
        ),
        migrations.CreateModel(
            name="ArticleTopic",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("topic", models.CharField(db_index=True, max_length=255)),
                (
                    "article",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="topic_links",
                        to="news.newsarticle",
                    ),
                ),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(
                        fields=("article", "topic"), name="unique_article_topic"
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="SavedArticle",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                (
                    "article",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="saves",
                        to="news.newsarticle",
                    ),
                ),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="saved_articles",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "ordering": ["-created_at"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("user", "article"), name="unique_saved_article"
                    )
                ],
            },
        ),
        migrations.RunPython(link_existing_topics, migrations.RunPython.noop),
    ]
