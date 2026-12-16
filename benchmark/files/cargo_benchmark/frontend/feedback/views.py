"""The pages: Ask, Answer (with the feedback form), My questions and Sign up."""
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from engine import config, registry, sqlrun

from . import services
from .forms import AskForm, FeedbackForm
from .models import Interaction

SCHEMA_NOTES = {
    "normal": "readable names, e.g. shipments.weight_kg",
    "mixed": "some names shortened, e.g. shpmnt.wt_kg",
    "cryptic": "coded names, e.g. tx7n.c10",
}


@login_required
def ask(request):
    menu, ollama_error = registry.menu()
    if request.method == "POST":
        form = AskForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            try:
                it = services.ask(request.user, d["question"], d["variant"], d["model_key"])
            except services.AskError as e:
                form.add_error(None, str(e))
            else:
                return redirect("answer", pk=it.pk)
    else:
        first = next((m["key"] for m in menu if m["installed"]), menu[0]["key"])
        form = AskForm(initial={"model_key": request.GET.get("model", first),
                                "variant": request.GET.get("variant", "normal"),
                                "question": request.GET.get("q", "")})
    schemas = [{"name": v, "note": SCHEMA_NOTES[v], "tables": sqlrun.schema_overview(v)} for v in config.VARIANTS]
    recent = Interaction.objects.filter(user=request.user)[:8]
    return render(request, "feedback/ask.html", {"form": form, "models": menu, "ollama_error": ollama_error,
                                                 "schemas": schemas, "recent": recent,
                                                 "selected_model": form["model_key"].value(),
                                                 "selected_variant": form["variant"].value() or "normal"})


@login_required
def answer(request, pk):
    it = get_object_or_404(Interaction, pk=pk)
    own = it.user_id == request.user.id
    if not (own or request.user.is_staff):
        raise PermissionDenied
    if request.method == "POST":
        if not own:
            raise PermissionDenied
        form = FeedbackForm(request.POST)
        if form.is_valid():
            d = form.cleaned_data
            services.submit_feedback(it, d["rating"], d["reason"], d["comment"], d["fixed_sql"])
            messages.success(request, "Thank you, your feedback is saved.")
            return redirect("answer", pk=it.pk)
    else:
        form = FeedbackForm(initial={"rating": it.rating or None, "reason": it.reason, "comment": it.comment,
                                     "fixed_sql": it.fixed_sql})
    return render(request, "feedback/answer.html", {"it": it, "form": form, "own": own})


@login_required
def history(request):
    page = Paginator(Interaction.objects.filter(user=request.user), 30).get_page(request.GET.get("page"))
    return render(request, "feedback/history.html", {"page": page})


def signup(request):
    if request.user.is_authenticated:
        return redirect("ask")
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("ask")
    return render(request, "registration/signup.html", {"form": form})
