"""Turn every benchmark question into a vector, then measure the similarity thresholds.

    python manage.py build_index                 # all three schemas (1,920 questions each)
    python manage.py build_index --variants normal

Needs Ollama with the embedding model: ollama pull nomic-embed-text. Questions already in the store are skipped,
so the command can be stopped and started again. Writes data/vectors.sqlite3 and data/calibration.json.
"""
import json
import time

from django.core.management.base import BaseCommand, CommandError

from engine import benchmark, config, vectors
from feedback import services


class Command(BaseCommand):
    help = "Turn every benchmark question into a vector (needs: ollama pull nomic-embed-text)."

    def add_arguments(self, parser):
        parser.add_argument("--variants", nargs="+", choices=config.VARIANTS, default=list(config.VARIANTS))
        parser.add_argument("--batch", type=int, default=32, help="questions per call to Ollama")
        parser.add_argument("--rebuild", action="store_true", help="embed every question again")

    def handle(self, *args, **o):
        store = services.store()
        by_text = {}                                     # the same text in two schemas is embedded once
        for variant in o["variants"]:
            have = set() if o["rebuild"] else store.keys("benchmark", variant)
            todo = [q for q in benchmark.questions(variant) if f"{variant}:{q['id']}" not in have]
            self.stdout.write(f"{variant}: {len(todo)} questions to embed ({len(have)} already done)")
            start = time.time()
            for i in range(0, len(todo), o["batch"]):
                chunk = todo[i:i + o["batch"]]
                new = [q["question"] for q in chunk if q["question"] not in by_text]
                if new:
                    try:
                        for text, vec in zip(new, vectors.embed(new)):
                            by_text[text] = vec
                    except vectors.EmbeddingUnavailable as e:
                        raise CommandError(str(e))
                store.add_many("benchmark", [
                    (f"{variant}:{q['id']}", variant, q["question"], by_text[q["question"]],
                     {"id": q["id"], "base_id": q["base_id"], "split": q["split"], "difficulty": q["difficulty"],
                      "style": q["style"]}) for q in chunk])
                done = min(i + o["batch"], len(todo))
                self.stdout.write(f"  {done}/{len(todo)}  ({time.time() - start:.0f} s)")
        self.stdout.write("Measuring the thresholds on the normal schema...")
        cal = vectors.calibrate(store, "normal")
        if cal is None:
            self.stdout.write(self.style.WARNING("Could not measure (numpy missing, or the normal schema is not "
                                                 "embedded); the default thresholds stay in use."))
            return
        cal["created"] = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(config.CALIBRATION_PATH, "w", encoding="utf-8") as f:
            json.dump(cal, f, indent=1)
        self.stdout.write(json.dumps({k: cal[k] for k in ("same_question", "nearest_other_question", "thresholds",
                                                          "share_of_paraphrase_pairs_above",
                                                          "share_of_other_questions_above",
                                                          "other_phrasing_found_in")}, indent=1))
        self.stdout.write(self.style.SUCCESS(f"Saved {config.CALIBRATION_PATH}. "
                                             "Run `python manage.py recheck_feedback` to check old feedback again."))
