"""The steps behind the pages and commands: ask a model, store the answer, check feedback, export it."""
import difflib
import threading

from django.db import transaction
from django.utils import timezone

from engine import benchmark, checks, config, exporting, pipelines, registry, sqlrun, vectors

from .models import Interaction

ASKED = "asked"                                       # vector collection of the questions asked in the app
_store = None
_store_lock = threading.Lock()


def store():
    global _store
    with _store_lock:
        if _store is None:
            _store = vectors.VectorStore()
        return _store


class AskError(Exception):
    """The model gave no answer (e.g. Ollama is not running); nothing was saved."""


# ---------------------------------------------------------------- asking

def ask(user, question, variant, model_key):
    """Ask the model, save the answer and return the new Interaction."""
    model = registry.get(model_key)
    out = pipelines.answer(question, variant, model)
    if out["model_error"] and not out["sql"]:
        raise AskError(out["model_error"])
    result = out["result"]
    it = Interaction(user=user, username=user.get_username() if user else "", question=question, variant=variant,
                     model_key=model["key"], model_label=model["label"], ollama_model=model["ollama"],
                     pipeline=model["pipeline"], sql=out["sql"], raw_output=out["raw"], model_error=out["model_error"],
                     pass1=out["pass1"], attempts=out["attempts"], seconds=out["seconds"], tokens=out["tokens"])
    store_result(it, result)
    refresh_match(it, save=False)
    it.save()
    return it


def store_result(it, result):
    """Copy a sqlrun.run result (first rows only) onto the Interaction."""
    p = sqlrun.preview(result)
    if p is None:
        it.exec_status, it.exec_error = "no_sql", "the model wrote no SQL"
        it.result_columns, it.result_rows, it.row_count = [], [], None
        return
    it.exec_status, it.exec_error = p["status"], p["error"] or ""
    it.result_columns, it.result_rows, it.row_count = p["columns"], p["rows"], p["row_count"]


def refresh_match(it, save=True):
    """Turn the question into a vector (if the embedding model is there), keep it in the vector store, and find
    the closest benchmark questions. Without the embedding model, only the text measure is used."""
    vector = None
    try:
        vector = vectors.embed([it.question])[0]
        store().add(ASKED, str(it.id), it.variant, it.question, vector, {"username": it.username})
        it.has_vector = True
    except (vectors.EmbeddingUnavailable, ValueError):
        it.has_vector = False
    it.benchmark_match = benchmark.match(it.question, it.variant, vector, store() if vector else None)
    it.test_like = bool(checks.evaluate({"question": it.question, "variant": it.variant, "rating": "",
                                         "benchmark": it.benchmark_match}, run=None)["test_like"])
    if save:
        it.save()
    return vector


# ---------------------------------------------------------------- feedback

def submit_feedback(it, rating, reason="", comment="", fixed_sql=""):
    it.rating = rating
    it.reason = reason if rating == "down" else ""
    it.comment = (comment or "").strip()
    it.fixed_sql = (fixed_sql or "").strip() if rating == "down" else ""
    it.feedback_at = timezone.now()
    it.review_decision, it.reviewed_by, it.reviewed_at = "", None, None     # new feedback needs a new decision
    recheck(it)
    return it


def neighbours(it, thresholds):
    """Other rated, not rejected feedback on a question that counts as the same one (same schema)."""
    found = {}
    vector = store().get(ASKED, str(it.id)) if it.has_vector else None
    if vector is not None:
        for hit in store().search(ASKED, it.variant, vector, k=20, exclude=[str(it.id)]):
            if hit["similarity"] >= thresholds["same_emb"]:
                found[hit["key"]] = hit["similarity"]
        rows = Interaction.objects.filter(pk__in=list(found)) if found else Interaction.objects.none()
    else:                                              # no vectors: compare the words
        rows, words = [], benchmark.words(it.question)
        for other in Interaction.objects.filter(variant=it.variant).exclude(pk=it.pk).exclude(rating=""):
            ratio = difflib.SequenceMatcher(None, benchmark.words(other.question), words).ratio()
            if ratio >= thresholds["same_text"]:
                found[str(other.pk)] = round(ratio, 4)
                rows.append(other)
    return [{"id": str(o.pk), "question": o.question, "rating": o.rating, "sql": o.sql, "fixed_sql": o.fixed_sql,
             "username": o.username, "similarity": found[str(o.pk)]}
            for o in rows if o.rating and o.status != "rejected" and o.pk != it.pk]


def user_stats(it):
    if not it.username:
        return {"checked": 0, "agreed": 0}
    qs = Interaction.objects.filter(username=it.username, gold_agreed__isnull=False).exclude(pk=it.pk)
    return {"checked": qs.count(), "agreed": qs.filter(gold_agreed=True).count()}


def recheck(it, save=True):
    """Run every check on this feedback and save the outcome. Feedback it conflicts with is flagged too."""
    t = config.thresholds()
    if not it.benchmark_match or "heldout_candidates" not in it.benchmark_match:   # saved before the candidates
        refresh_match(it, save=False)
    model_result = sqlrun.run(it.variant, it.sql) if it.sql else None      # all rows, not just the preview
    fb = {"question": it.question, "variant": it.variant, "rating": it.rating, "reason": it.reason,
          "comment": it.comment, "fixed_sql": it.fixed_sql, "sql": it.sql, "model_result": model_result,
          "benchmark": it.benchmark_match}
    res = checks.evaluate(fb, run=lambda q, strict=False: sqlrun.run(it.variant, q, strict),
                          neighbours=neighbours(it, t) if it.rating else [], user_stats=user_stats(it), thresholds=t)
    it.checks, it.auto_status, it.test_like = res["checks"], res["status"], res["test_like"]
    it.fixed_result, it.gold_agreed, it.gold_id = res["fixed_result"], res["gold_agreed"], res["gold_id"] or ""
    it.right_sql, it.wrong_sql = res["right_sql"] or "", res["wrong_sql"] or ""
    it.checked_at = timezone.now()
    if save:
        with transaction.atomic():
            it.save()
            _flag_conflicts(it, res["conflicts"])
    return res


def _flag_conflicts(it, ids):
    """Add a conflict flag to the other side of each conflict (without re-running all its checks)."""
    for other in Interaction.objects.filter(pk__in=ids):
        note = f"Conflicts with later feedback by {it.username or 'someone'} on the same question (\"{it.question}\")."
        if any(c.get("name") == "conflict" and c.get("message") == note for c in other.checks):
            continue
        other.checks = [c for c in other.checks if not (c.get("name") == "conflict" and c.get("outcome") == "pass")]
        other.checks.append({"name": "conflict", "title": checks.TITLES["conflict"], "outcome": "flag",
                             "message": note})
        other.checks = [c for c in other.checks if c.get("name") != "training"]
        if other.auto_status == "accepted":
            other.auto_status = "needs_review"
        other.save()


# ---------------------------------------------------------------- sharing and training

DUMP_FIELDS = ["id", "username", "source", "created_at", "question", "variant", "model_key", "model_label",
               "ollama_model", "pipeline", "sql", "raw_output", "model_error", "exec_status", "exec_error",
               "row_count", "pass1", "attempts", "seconds", "tokens", "rating", "reason", "comment", "fixed_sql",
               "feedback_at", "status", "review_decision", "review_note", "checks"]


def dump_row(it):
    row = {}
    for f in DUMP_FIELDS:
        v = getattr(it, f)
        if f in ("id",):
            v = str(v)
        elif f in ("created_at", "feedback_at"):
            v = v.isoformat() if v else None
        row[f] = v
    row["format"] = 1
    return row


def training_rows(target, fmt):
    """Rows for training from accepted feedback that is not close to a test question (exportable). Duplicates
    (same schema, same question words, same SQL) are written once. Returns (rows, number of duplicates)."""
    seen, rows, skipped = set(), [], 0
    for it in Interaction.objects.filter(exportable=True).order_by("created_at"):
        key = (it.variant, benchmark.words(it.question), checks.norm_sql(it.right_sql), checks.norm_sql(it.wrong_sql))
        if key in seen:
            skipped += 1
            continue
        seen.add(key)
        fb = {"id": str(it.id), "variant": it.variant, "question": it.question, "rating": it.rating,
              "right_sql": it.right_sql, "wrong_sql": it.wrong_sql, "fixed": bool(it.right_sql and it.fixed_sql)}
        if fmt == "sft":
            row = exporting.sft_row(target, fb)
            if row:
                rows.append(row)
        else:
            rows.extend(exporting.kto_rows(target, fb))
    return rows, skipped
