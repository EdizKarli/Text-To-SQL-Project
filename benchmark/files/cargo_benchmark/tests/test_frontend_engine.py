"""Unit tests for frontend/engine: safe SQL execution, the feedback validity checks, the vector store, the training
export and the model pipelines (with Ollama replaced by a fake). Standard library only; numpy is optional."""
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "frontend"))

from engine import benchmark, checks, config, exporting, pipelines, registry, sqlrun, vectors  # noqa: E402

T = dict(config.DEFAULT_THRESHOLDS)
HUBS_Q = "How many of our airports are cargo hubs?"            # benchmark question E01-CAS
HUBS_GOLD = "SELECT COUNT(*) AS hub_airports FROM airports WHERE is_cargo_hub = 1"
ALL_AIRPORTS = "SELECT COUNT(*) FROM airports"                  # a wrong answer to HUBS_Q (18 airports)


def run(sql, strict=False):
    return sqlrun.run("normal", sql, strict)


def feedback(rating, sql, fixed_sql="", reason="", comment="", question="Which airports are cargo hubs?", match=None):
    return {"question": question, "variant": "normal", "rating": rating, "reason": reason, "comment": comment,
            "fixed_sql": fixed_sql, "sql": sql, "model_result": run(sql) if sql else None, "benchmark": match}


def gold_match(similarity=0.99, heldout=None, text_heldout=None, candidates=()):
    """A benchmark match that points at E01-CAS, as benchmark.match() would return it."""
    return {"emb_nearest": {"id": "E01-CAS", "question": HUBS_Q, "split": "train", "similarity": similarity,
                            "method": "emb"},
            "emb_heldout": heldout, "text_nearest": None, "text_heldout": text_heldout,
            "heldout_candidates": list(candidates), "index": "ok"}


M74 = benchmark.get("normal", "M74-CAS")       # a test question: "How many flights were cancelled each month?"


def names(res, outcome):
    return {c["name"] for c in res["checks"] if c["outcome"] == outcome}


class TestSqlRun(unittest.TestCase):
    def test_select_and_what_it_reads(self):
        r = run("SELECT city FROM airports WHERE is_cargo_hub = 1")
        self.assertEqual(r["status"], "ok")
        self.assertEqual(r["tables"], ["airports"])
        self.assertIn("airports.city", r["columns_read"])
        self.assertIn("airports.is_cargo_hub", r["columns_read"])

    def test_count_star_still_reports_the_table(self):
        r = run(ALL_AIRPORTS)
        self.assertEqual(r["rows"], [(18,)])
        self.assertEqual(r["tables"], ["airports"])

    def test_writes_and_pragmas_are_blocked(self):
        for sql in ["DROP TABLE airports", "DELETE FROM airports", "UPDATE airports SET city = 'x'",
                    "INSERT INTO benchmark_meta VALUES ('x', 'y')", "CREATE TABLE evil (id INTEGER)",
                    "PRAGMA table_info(airports)", "ATTACH DATABASE 'x.db' AS x"]:
            with self.subTest(sql=sql):
                self.assertEqual(run(sql, strict=True)["status"], "blocked")
        self.assertEqual(run(ALL_AIRPORTS)["rows"], [(18,)])

    def test_strict_needs_exactly_one_statement(self):
        r = run("SELECT 1; SELECT 2", strict=True)
        self.assertEqual(r["status"], "error")
        self.assertIn("exactly one query", r["error"])
        self.assertEqual(run("SELECT 1; SELECT 2")["rows"], [(1,)])      # model SQL: first statement, as evaluate.py
        self.assertEqual(run("SELECT 1;", strict=True)["status"], "ok")

    def test_recursive_cte_allowed_and_timeout(self):
        self.assertEqual(run("WITH RECURSIVE r(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM r WHERE x < 5) "
                             "SELECT COUNT(*) FROM r")["rows"], [(5,)])
        r = sqlrun.run("normal", "WITH RECURSIVE r(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM r) SELECT COUNT(*) FROM r",
                       timeout=0.05)
        self.assertEqual(r["status"], "timeout")

    def test_empty_and_errors(self):
        self.assertEqual(run("  ")["status"], "empty_sql")
        self.assertEqual(run("SELECT nope FROM airports")["status"], "error")

    def test_same_result_and_preview(self):
        self.assertTrue(sqlrun.same_result(run("SELECT 1, 'a'"), run("SELECT 'a', 1")))
        self.assertFalse(sqlrun.same_result(run("SELECT 1"), run("SELECT 2")))
        p = sqlrun.preview(run("SELECT city FROM airports"), 3)
        self.assertEqual(len(p["rows"]), 3)
        self.assertEqual(p["row_count"], 18)


class TestChecks(unittest.TestCase):
    def evaluate(self, fb, **kw):
        return checks.evaluate(fb, run, thresholds=T, **kw)

    def test_unrated(self):
        self.assertEqual(self.evaluate(feedback("", HUBS_GOLD))["status"], "unrated")

    def test_up_on_good_sql_is_accepted(self):
        res = self.evaluate(feedback("up", HUBS_GOLD))
        self.assertEqual(res["status"], "accepted")
        self.assertEqual(res["right_sql"], HUBS_GOLD)
        self.assertIn("training", names(res, "info"))

    def test_up_on_failed_or_missing_sql_is_rejected(self):
        self.assertIn("model_sql_ran", names(self.evaluate(feedback("up", "SELECT nope FROM airports")), "reject"))
        self.assertEqual(self.evaluate(feedback("up", ""))["status"], "rejected")

    def test_down_needs_some_detail(self):
        self.assertEqual(self.evaluate(feedback("down", ALL_AIRPORTS))["status"], "rejected")
        self.assertEqual(self.evaluate(feedback("down", ALL_AIRPORTS, reason="wrong_filter"))["status"], "accepted")

    def test_fix_identical_to_model_sql_is_rejected(self):
        res = self.evaluate(feedback("down", ALL_AIRPORTS, fixed_sql="select count(*)  from airports;"))
        self.assertIn("fixed_sql_changed", names(res, "reject"))

    def test_fix_that_writes_or_fails_is_rejected(self):
        self.assertIn("fixed_sql_safe", names(self.evaluate(feedback("down", ALL_AIRPORTS, fixed_sql="DELETE FROM airports")),
                                              "reject"))
        self.assertIn("fixed_sql_runs", names(self.evaluate(feedback("down", ALL_AIRPORTS, fixed_sql="SELECT nope FROM x")),
                                              "reject"))

    def test_fix_with_the_same_rows_is_flagged(self):
        res = self.evaluate(feedback("down", ALL_AIRPORTS, fixed_sql="SELECT COUNT(*) FROM airports WHERE 1 = 1"))
        self.assertEqual(res["status"], "needs_review")
        self.assertIn("fixed_result_differs", names(res, "flag"))

    def test_good_fix_is_accepted_with_the_fix_as_right_sql(self):
        res = self.evaluate(feedback("down", ALL_AIRPORTS, fixed_sql=HUBS_GOLD))
        self.assertEqual(res["status"], "accepted")
        self.assertEqual((res["right_sql"], res["wrong_sql"]), (HUBS_GOLD, ALL_AIRPORTS))
        self.assertEqual(res["fixed_result"]["status"], "ok")

    def test_up_on_empty_result_is_flagged(self):
        res = self.evaluate(feedback("up", "SELECT city FROM airports WHERE 1 = 0"))
        self.assertIn("empty_result", names(res, "flag"))

    def test_gold_answer_confirms_or_rejects(self):
        m = gold_match()
        ok = self.evaluate(feedback("up", HUBS_GOLD, question=HUBS_Q, match=m))
        self.assertEqual((ok["status"], ok["gold_agreed"], ok["gold_id"]), ("accepted", True, "E01-CAS"))
        wrong_up = self.evaluate(feedback("up", ALL_AIRPORTS, question=HUBS_Q, match=m))
        self.assertEqual((wrong_up["status"], wrong_up["gold_agreed"]), ("rejected", False))
        wrong_down = self.evaluate(feedback("down", HUBS_GOLD, reason="other", question=HUBS_Q, match=m))
        self.assertEqual(wrong_down["status"], "rejected")
        right_down = self.evaluate(feedback("down", ALL_AIRPORTS, reason="wrong_filter", question=HUBS_Q, match=m))
        self.assertEqual((right_down["status"], right_down["gold_agreed"]), ("accepted", True))
        good_fix = self.evaluate(feedback("down", ALL_AIRPORTS, fixed_sql=HUBS_GOLD, question=HUBS_Q, match=m))
        self.assertEqual((good_fix["status"], good_fix["gold_agreed"]), ("accepted", True))
        bad_fix = self.evaluate(feedback("down", ALL_AIRPORTS, fixed_sql="SELECT -1", question=HUBS_Q, match=m))
        self.assertEqual(bad_fix["status"], "rejected")

    def test_gold_not_used_when_not_close_or_numbers_differ(self):
        far = self.evaluate(feedback("up", ALL_AIRPORTS, question=HUBS_Q, match=gold_match(similarity=0.80)))
        self.assertIn("gold", names(far, "skipped"))
        other_year = self.evaluate(feedback("up", ALL_AIRPORTS, question=HUBS_Q.replace("?", " in 2024?"),
                                            match=gold_match()))
        self.assertIn("gold", names(other_year, "skipped"))

    def test_near_copy_of_a_test_question_is_never_exported(self):
        self.assertEqual(M74["question"], "How many flights were cancelled each month?")
        copy = {"id": "M74-CAS", "question": M74["question"], "split": "test", "similarity": 0.97, "method": "text"}
        res = self.evaluate(feedback("up", HUBS_GOLD, question="How many flights got cancelled each month?",
                                     match=gold_match(0.5, text_heldout=copy)))
        self.assertTrue(res["test_like"])
        self.assertEqual(res["status"], "accepted")
        self.assertIn("test_question", names(res, "info"))
        unrated = self.evaluate(feedback("", HUBS_GOLD, question=M74["question"], match=gold_match(0.5, text_heldout=copy)))
        self.assertTrue(unrated["test_like"])

    def test_similar_words_with_other_numbers_are_not_a_copy(self):
        close = {"id": "M74-CAS", "question": M74["question"], "split": "test", "similarity": 0.95, "method": "text"}
        res = self.evaluate(feedback("up", HUBS_GOLD, question="How many flights were cancelled each month in 2024?",
                                     match=gold_match(0.5, text_heldout=close)))
        self.assertFalse(res["test_like"])

    def test_similar_vectors_alone_are_not_a_copy(self):
        close = {"id": "M74-CAS", "question": M74["question"], "split": "test", "similarity": 0.97, "method": "emb"}
        res = self.evaluate(feedback("up", HUBS_GOLD, question="How many flights are cancelled?",
                                     match=gold_match(0.5, heldout=close)))
        self.assertFalse(res["test_like"])

    def test_same_answer_as_a_test_question_is_never_exported(self):
        cands = [{"id": "E01-CAS", "split": "train", "similarity": 0.9, "method": "emb"},
                 {"id": "M74-CAS", "split": "test", "similarity": 0.9, "method": "emb"}]
        leak = self.evaluate(feedback("up", M74["gold_sql"], question="Show the cancellations per month",
                                      match=gold_match(0.5, candidates=cands)))
        self.assertTrue(leak["test_like"])
        self.assertTrue(any("M74-CAS" in c["message"] for c in leak["checks"] if c["name"] == "test_question"))
        fixed = self.evaluate(feedback("down", ALL_AIRPORTS, fixed_sql=M74["gold_sql"], question="Cancellations by month",
                                       match=gold_match(0.5, candidates=cands)))
        self.assertTrue(fixed["test_like"])

    def test_different_answer_from_the_test_questions_can_be_exported(self):
        cands = [{"id": "M74-CAS", "split": "test", "similarity": 0.95, "method": "emb"}]
        res = self.evaluate(feedback("up", HUBS_GOLD, match=gold_match(0.5, candidates=cands)))
        self.assertFalse(res["test_like"])
        self.assertIn("test_question", names(res, "pass"))
        self.assertIn("training", names(res, "info"))

    def test_conflicting_feedback_is_flagged(self):
        other_answer = {"id": "n1", "question": "Which airports are cargo hubs?", "rating": "up", "sql": ALL_AIRPORTS,
                        "fixed_sql": "", "username": "ediz", "similarity": 0.99}
        res = self.evaluate(feedback("up", HUBS_GOLD), neighbours=[other_answer])
        self.assertEqual((res["status"], res["conflicts"]), ("needs_review", ["n1"]))
        says_wrong = dict(other_answer, id="n2", rating="down", sql=HUBS_GOLD)
        self.assertEqual(self.evaluate(feedback("up", HUBS_GOLD), neighbours=[says_wrong])["conflicts"], ["n2"])
        agrees = dict(other_answer, id="n3", sql="SELECT COUNT(*) FROM airports WHERE is_cargo_hub = 1 AND 1 = 1")
        self.assertEqual(self.evaluate(feedback("up", HUBS_GOLD), neighbours=[agrees])["status"], "accepted")
        other_year = dict(other_answer, id="n4", question="Which airports were cargo hubs in 2024?")
        self.assertEqual(self.evaluate(feedback("up", HUBS_GOLD), neighbours=[other_year])["conflicts"], [])

    def test_unreliable_person_is_flagged(self):
        res = self.evaluate(feedback("up", HUBS_GOLD), user_stats={"checked": 6, "agreed": 1})
        self.assertIn("reliability", names(res, "flag"))
        res = self.evaluate(feedback("up", HUBS_GOLD), user_stats={"checked": 6, "agreed": 5})
        self.assertIn("reliability", names(res, "pass"))


class TestBenchmark(unittest.TestCase):
    def test_literals(self):
        self.assertEqual(benchmark.literals("How many shipments went to Japan in 2025?"), {"japan", "2025"})
        self.assertEqual(benchmark.literals("Flights from 'FRA' to NRT"), {"fra", "nrt"})
        self.assertTrue(benchmark.same_literals("How many airports are hubs?", "Count the hub airports"))

    def test_nearest_by_text_and_match_without_vectors(self):
        hit = benchmark.nearest_by_text(HUBS_Q, "normal")
        self.assertEqual((hit["id"], hit["similarity"]), ("E01-CAS", 1.0))
        held = benchmark.nearest_by_text(HUBS_Q, "normal", config.HELDOUT)
        self.assertIn(held["split"], config.HELDOUT)
        m = benchmark.match(HUBS_Q, "normal")
        self.assertEqual(m["index"], "no_vector")
        self.assertEqual(m["text_nearest"]["id"], "E01-CAS")
        self.assertEqual(len(m["heldout_candidates"]), config.LEAK_TEXT_CANDIDATES)
        self.assertTrue(all(c["split"] in config.HELDOUT for c in m["heldout_candidates"]))

    def test_top_by_text_is_sorted_and_gold_results_are_cached(self):
        hits = benchmark.top_by_text(HUBS_Q, "normal", k=4)
        self.assertEqual(hits[0]["id"], "E01-CAS")
        self.assertEqual([h["similarity"] for h in hits], sorted((h["similarity"] for h in hits), reverse=True))
        first = benchmark.gold_result("normal", "E01-CAS")
        self.assertEqual(first["status"], "ok")
        self.assertIs(benchmark.gold_result("normal", "E01-CAS"), first)


class TestVectorStore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = vectors.VectorStore(os.path.join(self.tmp.name, "v.sqlite3"), model="fake")

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_search_filter_exclude(self):
        self.store.add_many("benchmark", [("a", "normal", "A", [1, 0, 0], {"split": "train"}),
                                          ("b", "normal", "B", [0.9, 0.1, 0], {"split": "test"}),
                                          ("c", "normal", "C", [0, 0, 1], {"split": "train"}),
                                          ("d", "mixed", "D", [1, 0, 0], {"split": "train"})])
        self.assertEqual(self.store.count("benchmark"), 4)
        self.assertEqual(self.store.count("benchmark", "normal"), 3)
        hits = self.store.search("benchmark", "normal", [1, 0, 0], k=2)
        self.assertEqual([h["key"] for h in hits], ["a", "b"])
        self.assertAlmostEqual(hits[0]["similarity"], 1.0, places=4)
        test_only = self.store.search("benchmark", "normal", [1, 0, 0], k=1, where=lambda m: m["split"] == "test")
        self.assertEqual(test_only[0]["key"], "b")
        self.assertEqual(self.store.search("benchmark", "normal", [1, 0, 0], k=1, exclude=["a"])[0]["key"], "b")
        self.store.add("benchmark", "c", "normal", "C", [1, 0, 0])          # replacing a row reloads the cache
        self.assertEqual(self.store.count("benchmark", "normal"), 3)
        self.assertAlmostEqual(self.store.get("benchmark", "c")[0], 1.0, places=5)

    def test_calibration(self):
        try:
            import numpy  # noqa: F401
        except ImportError:
            self.skipTest("numpy is not installed")
        items = []
        for b, direction in enumerate([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]):
            for s in range(4):
                v = [x + 0.05 * ((s + k) % 3) for k, x in enumerate(direction)]
                items.append((f"q{b}{s}", "normal", f"q{b}{s}", v, {"base_id": f"B{b}", "split": "train"}))
        self.store.add_many("benchmark", items)
        cal = vectors.calibrate(self.store, "normal")
        self.assertEqual(cal["same_question_pairs"], 18)
        self.assertGreater(cal["same_question"]["p50"], cal["nearest_other_question"]["p50"])
        self.assertEqual(cal["thresholds"]["copy_emb"], cal["thresholds"]["gold_emb"])
        self.assertEqual(cal["other_phrasing_found_in"]["top1"], 1.0)


class TestExport(unittest.TestCase):
    FB = {"id": "x1", "variant": "normal", "question": HUBS_Q, "rating": "down", "right_sql": HUBS_GOLD,
          "wrong_sql": ALL_AIRPORTS, "fixed": True}

    def test_condition_a_row(self):
        row = exporting.sft_row("a", self.FB)
        self.assertEqual(row["condition"], "A")
        user, assistant = row["messages"]
        self.assertIn(f"Question: {HUBS_Q}", user["content"])
        self.assertTrue(user["content"].endswith("SQL:"))
        self.assertEqual(assistant["content"], HUBS_GOLD)

    def test_plan1_row_has_the_needed_tables(self):
        row = exporting.sft_row("plan1", self.FB)
        self.assertEqual(row["condition"], "P2")
        self.assertIn("airports", row["tables"])
        self.assertIn("CREATE TABLE airports", row["messages"][0]["content"])

    def test_kto_rows_and_no_sft_row_without_right_sql(self):
        rows = exporting.kto_rows("a", self.FB)
        self.assertEqual([r["label"] for r in rows], [True, False])
        self.assertIsNone(exporting.sft_row("a", dict(self.FB, right_sql="")))


class TestPipelines(unittest.TestCase):
    """Ollama is replaced by a fake that returns the given answers in order."""

    def fake(self, *answers):
        replies = iter(answers)
        return mock.patch.object(pipelines, "call", side_effect=lambda *a, **k: {"response": next(replies),
                                                                                 "eval_count": 5})

    def test_one_pass(self):
        with self.fake(ALL_AIRPORTS) as call:
            out = pipelines.answer("How many airports?", "normal", registry.get("base"))
        self.assertEqual((out["sql"], out["result"]["rows"], len(out["attempts"])), (ALL_AIRPORTS, [(18,)], 1))
        self.assertIn("Question: How many airports?", call.call_args[0][1])

    def test_plan1_retries_after_an_error(self):
        with self.fake("SELECT nope FROM airports", ALL_AIRPORTS) as call:
            out = pipelines.answer("How many airports?", "normal", registry.get("plan1-base"))
        self.assertEqual([a["exec"] for a in out["attempts"]], ["error", "ok"])
        self.assertEqual(out["sql"], ALL_AIRPORTS)
        self.assertIn("airports", out["pass1"]["tables"])
        self.assertIn("It failed with this error", call.call_args_list[1][0][1])

    def test_model_error_is_reported_not_raised(self):
        with mock.patch.object(pipelines, "call", side_effect=pipelines.ModelError("Ollama is off")):
            out = pipelines.answer("How many airports?", "normal", registry.get("base"))
        self.assertEqual((out["model_error"], out["sql"], out["result"]), ("Ollama is off", "", None))

    def test_menu_marks_installed_models(self):
        with mock.patch.object(registry, "installed_names", return_value=({"qwen2.5-coder:1.5b"}, None)):
            menu, error = registry.menu()
        self.assertIsNone(error)
        self.assertEqual({m["key"] for m in menu if m["installed"]}, {"base", "plan1-base"})


if __name__ == "__main__":
    unittest.main()
