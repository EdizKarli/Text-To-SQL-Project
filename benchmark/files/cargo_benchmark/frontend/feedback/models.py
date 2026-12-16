"""One table: every question asked in the app, the model's answer, the feedback on it and the result of the checks."""
import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

from engine.checks import REASONS

VARIANTS = [("normal", "normal"), ("mixed", "mixed"), ("cryptic", "cryptic")]
RATINGS = [("up", "👍 right"), ("down", "👎 wrong")]
STATUSES = [("unrated", "not rated"), ("accepted", "accepted"), ("needs_review", "needs review"),
            ("rejected", "rejected")]
DECISIONS = [("accepted", "accept"), ("rejected", "reject")]


class Interaction(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                             related_name="interactions")
    username = models.CharField(max_length=150, blank=True, help_text="kept so imported feedback keeps its author")
    source = models.CharField(max_length=200, default="local", help_text="'local', or the file it was imported from")
    created_at = models.DateTimeField(default=timezone.now)

    # the question
    question = models.TextField()
    variant = models.CharField("schema", max_length=10, choices=VARIANTS)
    model_key = models.CharField(max_length=40)
    model_label = models.CharField("model", max_length=200)
    ollama_model = models.CharField(max_length=200)
    pipeline = models.CharField(max_length=20)

    # the answer
    sql = models.TextField(blank=True)
    raw_output = models.TextField(blank=True)
    model_error = models.TextField(blank=True)
    exec_status = models.CharField(max_length=20, blank=True)
    exec_error = models.TextField(blank=True)
    result_columns = models.JSONField(default=list, blank=True)
    result_rows = models.JSONField(default=list, blank=True, help_text="first rows only")
    row_count = models.IntegerField(null=True, blank=True)
    pass1 = models.JSONField(null=True, blank=True, help_text="plan 1: the tables BM25 chose")
    attempts = models.JSONField(default=list, blank=True)
    seconds = models.FloatField(null=True, blank=True)
    tokens = models.IntegerField(null=True, blank=True)
    benchmark_match = models.JSONField(null=True, blank=True, help_text="closest benchmark questions")
    has_vector = models.BooleanField(default=False)

    # the feedback
    rating = models.CharField(max_length=4, choices=RATINGS, blank=True)
    reason = models.CharField(max_length=30, choices=list(REASONS.items()), blank=True)
    comment = models.TextField(blank=True)
    fixed_sql = models.TextField("fixed SQL", blank=True)
    fixed_result = models.JSONField(null=True, blank=True)
    feedback_at = models.DateTimeField(null=True, blank=True)

    # the checks
    checks = models.JSONField(default=list, blank=True)
    auto_status = models.CharField(max_length=20, choices=STATUSES, default="unrated")
    review_decision = models.CharField(max_length=20, choices=DECISIONS, blank=True,
                                       help_text="a reviewer's decision; it overrides the automatic status")
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
                                    related_name="reviews")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_note = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUSES, default="unrated", editable=False)
    test_like = models.BooleanField("close to a test question", default=False)
    exportable = models.BooleanField(default=False, editable=False)
    right_sql = models.TextField(blank=True, help_text="the SQL the feedback says is right")
    wrong_sql = models.TextField(blank=True, help_text="the SQL the feedback says is wrong")
    gold_agreed = models.BooleanField(null=True, blank=True, help_text="agreed with a benchmark gold answer")
    gold_id = models.CharField(max_length=20, blank=True)
    checked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "question and feedback"
        verbose_name_plural = "questions and feedback"

    def __str__(self):
        return f"{self.question[:60]} ({self.model_label}, {self.variant})"

    def save(self, *args, **kwargs):
        if not self.rating:
            self.status = "unrated"
        else:
            self.status = self.review_decision or self.auto_status
        self.exportable = self.status == "accepted" and not self.test_like
        super().save(*args, **kwargs)

    @property
    def result_preview(self):
        return {"status": self.exec_status, "error": self.exec_error, "columns": self.result_columns,
                "rows": self.result_rows, "row_count": self.row_count}
