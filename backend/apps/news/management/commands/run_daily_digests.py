from django.conf import settings
from django.core.management.base import BaseCommand

from apps.jobs.dispatch import expire_stale_jobs
from apps.news.tasks import generate_daily_digests_task


class Command(BaseCommand):
    help = "Generate today's digests now, in this process (for a cron job)."

    def handle(self, *args, **options):
        settings.JOB_RUNNER = "inline"
        expire_stale_jobs()
        self.stdout.write(f"Processed {generate_daily_digests_task()} digest(s).")
