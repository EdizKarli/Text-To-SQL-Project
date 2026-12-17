"""Write every question and its feedback to a JSONL file, to share with the team (commit this file, not the
database), e.g. once before each training round. Teammates add it to their own database with import_feedback.

    python manage.py export_feedback                       # exports/feedback_<date>.jsonl
    python manage.py export_feedback --out exports/basil_2026-12-20.jsonl
"""
import json
import os
import time

from django.core.management.base import BaseCommand

from feedback import services
from feedback.models import Interaction


class Command(BaseCommand):
    help = "Write all questions and feedback to a JSONL file (one JSON object per line)."

    def add_arguments(self, parser):
        parser.add_argument("--out", help="output file (default: exports/feedback_<date>.jsonl)")
        parser.add_argument("--rated-only", action="store_true", help="leave out questions without feedback")

    def handle(self, *args, **o):
        out = o["out"] or os.path.join("exports", f"feedback_{time.strftime('%Y-%m-%d_%H%M')}.jsonl")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        qs = Interaction.objects.order_by("created_at")
        if o["rated_only"]:
            qs = qs.exclude(rating="")
        n = 0
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            for it in qs:
                f.write(json.dumps(services.dump_row(it), ensure_ascii=False) + "\n")
                n += 1
        self.stdout.write(self.style.SUCCESS(f"{n} rows -> {out}"))
