"""Write accepted feedback as training rows for one of our models.

    python manage.py export_training --target a                  # condition A rows (finetune/build_dataset.py)
    python manage.py export_training --target plan1              # plan 1 pass-2 rows (two_pass/plan1/build_data.py)
    python manage.py export_training --target a --format kto     # good/bad rows for preference training later

Only feedback with status 'accepted' that is not close to a test or holdout question is written. In the sft
format every row is a question with its correct SQL (a 👍 answer, or the fixed SQL of a 👎).
"""
import json
import os
import time

from django.core.management.base import BaseCommand

from engine.exporting import TARGETS
from feedback import services


class Command(BaseCommand):
    help = "Write accepted feedback as training rows (JSONL) for model A or plan 1."

    def add_arguments(self, parser):
        parser.add_argument("--target", choices=TARGETS, required=True)
        parser.add_argument("--format", choices=["sft", "kto"], default="sft")
        parser.add_argument("--out", help="output file (default: exports/train_<target>_<format>_<date>.jsonl)")

    def handle(self, *args, **o):
        rows, duplicates = services.training_rows(o["target"], o["format"])
        out = o["out"] or os.path.join("exports", f"train_{o['target']}_{o['format']}_{time.strftime('%Y-%m-%d')}.jsonl")
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        self.stdout.write(self.style.SUCCESS(f"{len(rows)} rows -> {out} ({duplicates} duplicates left out)"))
