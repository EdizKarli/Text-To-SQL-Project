"""Forms. The first validity checks happen here, before anything is saved."""
import re

from django import forms

from engine import registry
from engine.checks import REASONS

from .models import VARIANTS


class AskForm(forms.Form):
    model_key = forms.ChoiceField(label="Model", choices=[(m["key"], m["label"]) for m in registry.MODELS])
    variant = forms.ChoiceField(label="Schema", choices=VARIANTS, initial="normal")
    question = forms.CharField(label="Question", max_length=1000,
                               widget=forms.Textarea(attrs={"rows": 3, "placeholder": "e.g. How many airports are cargo hubs?"}))

    def clean_question(self):
        q = " ".join(self.cleaned_data["question"].split())
        if not re.search(r"[A-Za-z]", q):
            raise forms.ValidationError("Write the question in words.")
        if len(q.split()) < 2:
            raise forms.ValidationError("Write a full question (at least two words).")
        return q

    def clean_model_key(self):
        key = self.cleaned_data["model_key"]
        menu, error = registry.menu()
        if error:
            raise forms.ValidationError(error)
        if not next(m for m in menu if m["key"] == key)["installed"]:
            raise forms.ValidationError("This model is not installed in Ollama yet (see frontend/README.md).")
        return key


class FeedbackForm(forms.Form):
    rating = forms.ChoiceField(choices=[("up", "👍 right"), ("down", "👎 wrong")], widget=forms.RadioSelect)
    reason = forms.ChoiceField(label="What is wrong?", required=False,
                               choices=[("", "choose…")] + list(REASONS.items()))
    comment = forms.CharField(label="Comment", required=False, max_length=2000,
                              widget=forms.Textarea(attrs={"rows": 2}))
    fixed_sql = forms.CharField(label="Fixed SQL (optional): the query that gives the right answer", required=False,
                                max_length=5000, widget=forms.Textarea(attrs={"rows": 4, "spellcheck": "false",
                                                                              "class": "sql"}))

    def clean(self):
        data = super().clean()
        if data.get("rating") == "down":
            if not (data.get("reason") or data.get("comment", "").strip() or data.get("fixed_sql", "").strip()):
                raise forms.ValidationError("For a 👎, choose what is wrong, write a comment or give the fixed SQL.")
        elif data.get("rating") == "up":
            data["reason"], data["fixed_sql"] = "", ""      # a 👍 accepts the model's SQL as it is
        return data
