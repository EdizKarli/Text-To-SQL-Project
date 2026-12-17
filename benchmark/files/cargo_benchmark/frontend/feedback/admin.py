"""The review page: /admin/ (staff users only). Filter by status, open a row, read the checks, accept or reject."""
from django.contrib import admin, messages
from django.utils import timezone
from django.utils.html import format_html, format_html_join

from . import services
from .models import Interaction

ICONS = {"pass": "✓", "flag": "⚑", "reject": "✗", "info": "ℹ", "skipped": "–"}


@admin.register(Interaction)
class InteractionAdmin(admin.ModelAdmin):
    list_display = ("created_at", "username", "short_question", "model_label", "variant", "rating", "status",
                    "exportable", "gold_agreed")
    list_filter = ("status", "rating", "model_key", "variant", "exportable", "test_like", "source")
    search_fields = ("question", "sql", "fixed_sql", "comment", "username")
    date_hierarchy = "created_at"
    actions = ["accept", "reject", "clear_decision", "run_checks_again"]
    fieldsets = [
        ("Decision", {"fields": ("status", "auto_status", "review_decision", "review_note", "reviewed_by",
                                 "reviewed_at")}),
        ("Checks", {"fields": ("checks_table", "exportable", "test_like", "gold_id", "gold_agreed", "checked_at")}),
        ("Question", {"fields": ("question", "variant", "model_label", "ollama_model", "pipeline", "username",
                                 "source", "created_at")}),
        ("Answer", {"fields": ("sql", "exec_status", "exec_error", "row_count", "result_table", "seconds",
                               "model_error")}),
        ("Feedback", {"fields": ("rating", "reason", "comment", "fixed_sql", "fixed_result_table", "feedback_at")}),
        ("Details", {"classes": ["collapse"], "fields": ("pass1", "attempts", "benchmark_match", "raw_output",
                                                          "right_sql", "wrong_sql")}),
    ]
    readonly_fields = [f.name for f in Interaction._meta.fields if f.name not in ("review_decision", "review_note")] \
        + ["checks_table", "result_table", "fixed_result_table"]

    def has_add_permission(self, request):
        return False

    @admin.display(description="question")
    def short_question(self, obj):
        return obj.question if len(obj.question) <= 80 else obj.question[:77] + "…"

    @admin.display(description="checks")
    def checks_table(self, obj):
        if not obj.checks:
            return "no checks yet"
        rows = format_html_join("", "<tr><td>{}</td><td>{}</td><td>{}</td></tr>",
                                ((ICONS.get(c.get("outcome"), "?") + " " + c.get("outcome", ""), c.get("title", ""),
                                  c.get("message", "")) for c in obj.checks))
        return format_html("<table>{}</table>", rows)

    @admin.display(description="result (first rows)")
    def result_table(self, obj):
        return _table(obj.result_columns, obj.result_rows)

    @admin.display(description="fixed SQL result (first rows)")
    def fixed_result_table(self, obj):
        r = obj.fixed_result or {}
        if r.get("status") != "ok":
            return r.get("error") or "-"
        return _table(r.get("columns"), r.get("rows"))

    def save_model(self, request, obj, form, change):
        if "review_decision" in form.changed_data:
            obj.reviewed_by = request.user if obj.review_decision else None
            obj.reviewed_at = timezone.now() if obj.review_decision else None
        super().save_model(request, obj, form, change)

    def _decide(self, request, queryset, decision):
        n = 0
        for obj in queryset.exclude(rating=""):
            obj.review_decision = decision
            obj.reviewed_by = request.user if decision else None
            obj.reviewed_at = timezone.now() if decision else None
            obj.save()
            n += 1
        return n

    @admin.action(description="Accept the selected feedback")
    def accept(self, request, queryset):
        self.message_user(request, f"{self._decide(request, queryset, 'accepted')} accepted.", messages.SUCCESS)

    @admin.action(description="Reject the selected feedback")
    def reject(self, request, queryset):
        self.message_user(request, f"{self._decide(request, queryset, 'rejected')} rejected.", messages.SUCCESS)

    @admin.action(description="Remove the reviewer's decision (back to the automatic status)")
    def clear_decision(self, request, queryset):
        self.message_user(request, f"{self._decide(request, queryset, '')} reset.", messages.SUCCESS)

    @admin.action(description="Run the checks again")
    def run_checks_again(self, request, queryset):
        n = 0
        for obj in queryset.exclude(rating=""):
            services.recheck(obj)
            n += 1
        self.message_user(request, f"Checked {n} again.", messages.SUCCESS)


def _table(columns, rows):
    if not columns:
        return "-"
    head = format_html_join("", "<th>{}</th>", ((c,) for c in columns))
    body = format_html_join("", "<tr>{}</tr>", ((format_html_join("", "<td>{}</td>", (("NULL" if v is None else v,)
                                                                                    for v in r)),) for r in rows or []))
    return format_html("<table><tr>{}</tr>{}</table>", head, body)
