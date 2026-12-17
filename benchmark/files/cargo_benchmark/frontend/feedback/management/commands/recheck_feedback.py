"""Run the checks again on all feedback, e.g. after build_index or after changing the thresholds.

    python manage.py recheck_feedback

Questions without a vector get one (if the embedding model is installed), and every question's closest benchmark
questions are found again. A reviewer's decision is kept.
"""
import collections

from django.core.management.base import BaseCommand

from feedback import services
from feedback.models import Interaction


class Command(BaseCommand):
    help = "Run the validity checks again on every question and its feedback."

    def handle(self, *args, **o):
        counts = collections.Counter()
        for it in Interaction.objects.order_by("created_at"):
            services.refresh_match(it, save=False)
            if it.rating:
                services.recheck(it)
            else:
                it.save()
            counts[it.status] += 1
        self.stdout.write(", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) or "nothing to check")
