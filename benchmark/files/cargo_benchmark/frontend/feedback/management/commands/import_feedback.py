"""Add feedback files written by export_feedback to this database.

    python manage.py import_feedback exports/feedback_ediz_2026-12-20.jsonl [more files]

Rows already in the database (same id) are skipped, so importing a file twice changes nothing. Every imported row
is checked again here, with this database's other feedback; reviewer decisions are not copied.
"""
import json
import os
import uuid

from django.core.management.base import BaseCommand, CommandError
from django.utils.dateparse import parse_datetime

from engine import config, registry, sqlrun
from feedback import services
from feedback.models import Interaction

TEXT = ["username", "question", "model_key", "model_label", "ollama_model", "pipeline", "sql", "raw_output",
        "model_error", "exec_status", "exec_error", "rating", "reason", "comment", "fixed_sql"]


class Command(BaseCommand):
    help = "Add exported feedback files to this database (skips rows that are already here)."

    def add_arguments(self, parser):
        parser.add_argument("files", nargs="+")

    def handle(self, *args, **o):
        added = skipped = bad = 0
        for path in o["files"]:
            if not os.path.exists(path):
                raise CommandError(f"no such file: {path}")
            with open(path, encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    if not line.strip():
                        continue
                    try:
                        row = json.loads(line)
                        row["id"] = str(uuid.UUID(str(row["id"])))
                        if Interaction.objects.filter(pk=row["id"]).exists():
                            skipped += 1
                            continue
                        it = self._build(row, path)
                    except (ValueError, KeyError) as e:
                        self.stderr.write(f"{path} line {n}: skipped ({e})")
                        bad += 1
                        continue
                    services.refresh_match(it, save=False)
                    if it.rating:
                        services.recheck(it)
                    else:
                        it.save()
                    added += 1
        self.stdout.write(self.style.SUCCESS(f"added {added}, already here {skipped}, unreadable {bad}"))

    def _build(self, row, path):
        if row.get("variant") not in config.VARIANTS:
            raise ValueError(f"unknown schema {row.get('variant')!r}")
        if row.get("rating", "") not in ("", "up", "down"):
            raise ValueError(f"unknown rating {row.get('rating')!r}")
        it = Interaction(id=row["id"], source=f"import:{os.path.basename(path)}", variant=row["variant"],
                         **{k: (row.get(k) or "") for k in TEXT})
        if not it.question.strip():
            raise ValueError("empty question")
        if it.model_key in registry.BY_KEY and not it.model_label:
            it.model_label = registry.BY_KEY[it.model_key]["label"]
        it.created_at = parse_datetime(row.get("created_at") or "") or it.created_at
        it.feedback_at = parse_datetime(row.get("feedback_at") or "") if row.get("feedback_at") else None
        it.row_count = row.get("row_count")
        it.pass1, it.attempts = row.get("pass1"), row.get("attempts") or []
        it.seconds, it.tokens = row.get("seconds"), row.get("tokens")
        if it.sql:                                       # the result is computed again from this computer's database
            services.store_result(it, sqlrun.run(it.variant, it.sql))
        return it
