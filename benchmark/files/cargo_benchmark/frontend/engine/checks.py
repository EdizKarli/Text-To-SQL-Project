"""Validity checks for one piece of feedback.

Every check gives an outcome:
  reject   the feedback contradicts itself or the facts            -> status 'rejected'
  flag     it may be wrong; a person should look                   -> status 'needs_review'
  pass     the check found nothing wrong
  info     a note that does not change the status (e.g. 'not exported: close to a test question')
  skipped  the check could not run (e.g. no benchmark question close enough)
With no reject and no flag the feedback is 'accepted' (automatic approval).

What a piece of feedback claims:
  👍                 the model's SQL is right
  👎 + fixed SQL     the model's SQL is wrong and the fixed SQL is right
  👎 alone           the model's SQL is wrong
evaluate() turns that into right_sql / wrong_sql and checks the claim against the SQL results, the benchmark's
gold answers, other people's feedback on the same question, and the person's past agreement with the gold answers.

Leakage (test_like: kept, but never exported for training) has two rules, because on this benchmark a similarity
score cannot tell a rewording of a test question from a different question:
  near-copy    almost the same words as a test/holdout question, with the same numbers and names
  same answer  the accepted SQL gives the same result as the gold SQL of one of the closest test/holdout questions
"""
import re

from . import benchmark, config, sqlrun

REASONS = {
    "wrong_tables": "uses the wrong tables",
    "wrong_columns": "returns the wrong columns",
    "wrong_filter": "filters the wrong rows",
    "wrong_aggregation": "counts, sums or groups wrongly",
    "wrong_order": "wrong order or limit",
    "sql_error": "the SQL does not run",
    "other": "something else",
}

TITLES = {
    "detail": "A 👎 says what is wrong",
    "model_sql_ran": "The rating fits whether the SQL ran",
    "fixed_sql_safe": "Fixed SQL is one reading query",
    "fixed_sql_runs": "Fixed SQL runs",
    "fixed_sql_changed": "Fixed SQL changes the query",
    "fixed_result_differs": "Fixed SQL changes the result",
    "empty_result": "The accepted answer has rows",
    "gold": "Agrees with the benchmark's gold answer",
    "conflict": "No conflicting feedback on the same question",
    "reliability": "Your earlier feedback agreed with the gold answers",
    "test_question": "Not a test question",
    "training": "Use for training",
}


def norm_sql(sql):
    return re.sub(r"\s+", " ", (sql or "").strip().rstrip(";")).strip().lower()


def _check(name, outcome, message):
    return {"name": name, "title": TITLES[name], "outcome": outcome, "message": message}


def claims(rating, sql, fixed_sql):
    """(right_sql, wrong_sql) that a piece of feedback claims; the fixed SQL counts only with a 👎."""
    if rating == "up":
        return sql or None, None
    if rating == "down":
        return (fixed_sql or None), (sql or None)
    return None, None


def status_of(checks, rating):
    if not rating:
        return "unrated"
    outcomes = {c["outcome"] for c in checks}
    if "reject" in outcomes:
        return "rejected"
    if "flag" in outcomes:
        return "needs_review"
    return "accepted"


def evaluate(fb, run, neighbours=(), user_stats=None, thresholds=None):
    """Check one piece of feedback.

    fb: dict with question, variant, rating ('up' / 'down' / ''), reason, comment, fixed_sql, sql (the model's
        query), model_result (sqlrun.run of the model's query, or None) and benchmark (benchmark.match, or None).
    run(sql, strict): sqlrun.run on fb's schema (tests pass a fake).
    neighbours: other rated, not rejected feedback on a question that counts as the same one:
        dicts with id, question, rating, sql, fixed_sql, username, similarity.
    user_stats: {'checked': n, 'agreed': k}: this person's earlier gold checks (without this feedback).

    Returns a dict: checks, status, test_like, right_sql, wrong_sql, fixed_result (sqlrun.preview or None),
    gold_agreed (True / False / None when not checked), gold_id, conflicts (ids of neighbours in conflict).
    """
    t = thresholds or config.thresholds()
    rating = fb.get("rating") or ""
    fixed = (fb.get("fixed_sql") or "").strip() if rating == "down" else ""
    sql = (fb.get("sql") or "").strip()
    model_result = fb.get("model_result")
    checks = []
    out = {"checks": checks, "status": "unrated", "test_like": False, "right_sql": None, "wrong_sql": None,
           "fixed_result": None, "gold_agreed": None, "gold_id": None, "conflicts": []}

    # Leakage, part 1 (every question, rated or not): a near-copy of a test or holdout question.
    copy = _copy_of_heldout(fb, t)
    out["test_like"] = bool(copy)
    if not rating:
        checks.append(_copy_check(copy) if copy else
                      _check("test_question", "pass", "Not a copy of a test or holdout question."))
        return out

    cache = {}

    def run_cached(q, strict=False):
        key = (norm_sql(q), strict)
        if key not in cache:
            cache[key] = run(q, strict)
        return cache[key]

    model_ok = bool(model_result) and model_result.get("status") == "ok"

    # 1. a 👎 must say what is wrong
    if rating == "down" and not (fb.get("reason") or (fb.get("comment") or "").strip() or fixed):
        checks.append(_check("detail", "reject", "A 👎 needs a reason, a comment or a fixed SQL."))

    # 2. a 👍 on a query that did not run is a careless click
    if rating == "up":
        if not sql:
            checks.append(_check("model_sql_ran", "reject", "You gave 👍, but the model wrote no SQL."))
        elif not model_ok:
            err = (model_result or {}).get("error") or "it did not run"
            checks.append(_check("model_sql_ran", "reject", f"You gave 👍, but the model's SQL failed: {err}"))
        else:
            checks.append(_check("model_sql_ran", "pass", "The model's SQL ran without an error."))
    elif not model_ok:
        checks.append(_check("model_sql_ran", "pass", "The model's SQL failed, so a 👎 fits."))

    # 3. the fixed SQL
    fixed_result = None
    fixed_ok = False
    if fixed:
        fixed_result = run_cached(fixed, True)
        out["fixed_result"] = sqlrun.preview(fixed_result)
        st = fixed_result["status"]
        if st in ("blocked", "empty_sql") or (st == "error" and "exactly one query" in (fixed_result["error"] or "")):
            checks.append(_check("fixed_sql_safe", "reject", f"The fixed SQL was refused: {fixed_result['error']}."))
        elif st != "ok":
            checks.append(_check("fixed_sql_safe", "pass", "The fixed SQL is one reading query."))
            checks.append(_check("fixed_sql_runs", "reject", f"The fixed SQL does not run: {fixed_result['error']}"))
        else:
            fixed_ok = True
            checks.append(_check("fixed_sql_safe", "pass", "The fixed SQL is one reading query."))
            checks.append(_check("fixed_sql_runs", "pass",
                                 f"The fixed SQL runs and returns {fixed_result['row_count']} rows."))
            if norm_sql(fixed) == norm_sql(sql):
                fixed_ok = False
                checks.append(_check("fixed_sql_changed", "reject",
                                     "The fixed SQL is the same as the model's SQL, so it fixes nothing."))
            elif model_ok and sqlrun.same_result(model_result, fixed_result):
                checks.append(_check("fixed_result_differs", "flag",
                                     "The fixed SQL returns the same rows as the model's SQL. Either the model "
                                     "was right (then the 👎 is wrong) or the fix is wrong too."))
            elif model_ok:
                checks.append(_check("fixed_result_differs", "pass", "The fixed SQL gives a different result."))

    right_sql, wrong_sql = claims(rating, sql, fixed if fixed_ok else "")
    out["right_sql"], out["wrong_sql"] = right_sql, wrong_sql
    right_result = model_result if rating == "up" else (fixed_result if fixed_ok else None)

    # 4. an accepted answer without rows is suspicious (it can still be right: then a reviewer accepts it)
    if right_result and right_result.get("status") == "ok":
        if right_result.get("row_count") == 0:
            checks.append(_check("empty_result", "flag", "The answer you accept returns no rows."))
        else:
            checks.append(_check("empty_result", "pass", f"The answer you accept returns {right_result['row_count']} rows."))

    # Leakage, part 2: would training on this row teach the answer of a test or holdout question?
    if copy:
        checks.append(_copy_check(copy))
    elif right_result and right_result.get("status") == "ok" and right_result.get("row_count"):
        hit, compared = _same_answer_as_heldout(fb, right_result)
        if hit:
            out["test_like"] = True
            checks.append(_check("test_question", "info",
                                 f"The answer you accept gives the same result as the gold answer of {hit['split']} "
                                 f"question {hit['id']} (\"{hit['question']}\"). Training on it would teach a test "
                                 "answer, so it is never used for training."))
        elif compared:
            checks.append(_check("test_question", "pass", f"Not a copy of a test question, and its result differs "
                                                          f"from the gold answers of the {compared} closest test and "
                                                          "holdout questions."))
        else:
            checks.append(_check("test_question", "skipped", "No test or holdout questions to compare the answer with."))
    else:
        checks.append(_check("test_question", "pass", "Not a copy of a test or holdout question (there is no "
                                                      "accepted answer with rows to compare)."))

    # 5. the benchmark's gold answer, when the same question is in the benchmark
    gold_q = _gold_question(fb, t)
    trivial_down = rating == "down" and not fixed_ok and not model_ok
    if gold_q is None:
        checks.append(_check("gold", "skipped", "No benchmark question is close enough to compare with."))
    elif _has_problem(checks, rejects_only=True):
        checks.append(_check("gold", "skipped", "Not compared with the gold answer, because of the problem above."))
    elif trivial_down:
        checks.append(_check("gold", "skipped", "Not needed: the model's SQL failed."))
    else:
        gold_result = benchmark.gold_result(fb["variant"], gold_q["id"])
        if not gold_result or gold_result["status"] != "ok":
            checks.append(_check("gold", "skipped", f"The gold SQL of {gold_q['id']} did not run."))
        else:
            out["gold_id"] = gold_q["id"]
            label = (f"benchmark question {gold_q['id']} (\"{gold_q['question']}\", "
                     f"similarity {gold_q['similarity']:.2f})")
            model_right = model_ok and sqlrun.same_result(model_result, gold_result)
            if rating == "up":
                agrees = model_right
                msg = ("The model's answer matches the gold answer of " if agrees else
                       "You gave 👍, but the model's answer differs from the gold answer of ") + label + "."
            elif fixed_ok:
                fix_right = sqlrun.same_result(fixed_result, gold_result)
                agrees = fix_right and not model_right
                if model_right:
                    msg = f"The model's answer already matches the gold answer of {label}, so the 👎 looks wrong."
                elif fix_right:
                    msg = f"Your fixed SQL matches the gold answer of {label}."
                else:
                    msg = f"Your fixed SQL gives a different answer from the gold answer of {label}."
            else:                                      # 👎 alone: was the model really wrong?
                agrees = not model_right
                msg = (f"The model's answer differs from the gold answer of {label}, so the 👎 is confirmed."
                       if agrees else f"The model's answer matches the gold answer of {label}, so the 👎 looks wrong.")
            checks.append(_check("gold", "pass" if agrees else "reject", msg))
            out["gold_agreed"] = agrees
            if agrees:                                 # the gold answer settles an empty result
                for c in checks:
                    if c["name"] == "empty_result" and c["outcome"] == "flag":
                        c.update(outcome="pass", message="The answer returns no rows, and so does the gold answer.")

    # 6. other people's feedback on the same question
    if not _has_problem(checks, rejects_only=True):
        conflicts = []
        for n in neighbours:
            if not benchmark.same_literals(fb["question"], n["question"]):
                continue
            n_right, n_wrong = claims(n["rating"], n.get("sql"), n.get("fixed_sql"))
            clash = None
            if right_sql and n_right and norm_sql(right_sql) != norm_sql(n_right) and \
                    not sqlrun.same_result(run_cached(right_sql, rating == "down"), run_cached(n_right, n["rating"] == "down")):
                clash = "accepts a different answer"
            elif right_sql and n_wrong and sqlrun.same_result(run_cached(right_sql, rating == "down"), run_cached(n_wrong)):
                clash = "says this answer is wrong"
            elif wrong_sql and n_right and sqlrun.same_result(run_cached(wrong_sql), run_cached(n_right, n["rating"] == "down")):
                clash = "says this answer is right"
            if clash:
                conflicts.append(n["id"])
                who = n.get("username") or "someone"
                checks.append(_check("conflict", "flag", f"Feedback by {who} on the same question (\"{n['question']}\") "
                                                         f"{clash}."))
        if not conflicts:
            checks.append(_check("conflict", "pass", "No other feedback on the same question disagrees."
                                 if neighbours else "Nobody else has rated the same question yet."))
        out["conflicts"] = conflicts

    # 7. the person's record against the gold answers
    stats = dict(user_stats or {"checked": 0, "agreed": 0})
    if out["gold_agreed"] is not None:
        stats = {"checked": stats["checked"] + 1, "agreed": stats["agreed"] + int(out["gold_agreed"])}
    if stats["checked"] >= t["reliability_min_checks"]:
        rate = stats["agreed"] / stats["checked"]
        outcome = "flag" if rate < t["reliability_min_rate"] else "pass"
        checks.append(_check("reliability", outcome, f"{stats['agreed']} of {stats['checked']} of your checked "
                                                     f"answers agreed with the gold answers."))

    # 8. what training can use
    status = status_of(checks, rating)
    if status == "accepted":
        if out["test_like"]:
            msg = "Accepted, but never exported for training (too close to a test question)."
        elif right_sql:
            msg = "Can be exported for training as a question and correct SQL pair."
        else:
            msg = "Kept, but not usable for normal fine-tuning (no correct SQL); only for preference training later."
        checks.append(_check("training", "info", msg))
    out["status"] = status
    return out


def _has_problem(checks, rejects_only=False):
    bad = {"reject"} if rejects_only else {"reject", "flag"}
    return any(c["outcome"] in bad for c in checks)


def _copy_of_heldout(fb, t):
    """The test or holdout question that this question nearly copies, or None. A near-copy has almost the same
    words (or vectors) and the same numbers and names, so '... in 2024' is not a copy of '... in 2025'."""
    match = fb.get("benchmark") or {}
    for key, limit in (("text_heldout", t["copy_text"]), ("emb_heldout", t["copy_emb"])):
        m = match.get(key)
        if m and m["similarity"] >= limit and benchmark.same_literals(fb["question"], m["question"]):
            return m
    return None


def _copy_check(copy):
    return _check("test_question", "info", f"Almost the same as {copy['split']} question {copy['id']} "
                                           f"(\"{copy['question']}\"), so it is never used for training.")


def _same_answer_as_heldout(fb, right_result):
    """The first of the closest test/holdout questions whose gold SQL gives the same result as right_result (or
    None), and how many gold results were compared."""
    compared = 0
    for c in (fb.get("benchmark") or {}).get("heldout_candidates") or []:
        gold = benchmark.gold_result(fb["variant"], c["id"])
        if not gold or gold.get("status") != "ok":
            continue
        compared += 1
        if sqlrun.same_result(right_result, gold):
            return dict(c, question=benchmark.get(fb["variant"], c["id"])["question"]), compared
    return None, compared


def _gold_question(fb, t):
    """The benchmark question to compare with: close enough by vectors or by text, and with the same numbers
    and names. Returns its row from the benchmark (with the similarity) or None."""
    match = fb.get("benchmark") or {}
    for key, limit in (("emb_nearest", t["gold_emb"]), ("text_nearest", t["gold_text"])):
        m = match.get(key)
        if m and m["similarity"] >= limit:
            row = benchmark.get(fb["variant"], m["id"])
            if row and benchmark.same_literals(fb["question"], row["question"]):
                return dict(row, similarity=m["similarity"])
    return None
