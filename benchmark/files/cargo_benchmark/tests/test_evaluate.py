"""Unit tests for evaluation/evaluate.py: relaxed/strict result matching and read-only SQL execution."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "evaluation"))

import evaluate as ev  # noqa: E402

DB_PATH = os.path.join(ROOT, "databases", "cargo_normal.db")


class TestSameRelaxed(unittest.TestCase):
    """Verify order-insensitive, column-permutation-insensitive, precision-tolerant matching."""

    def test_exact_match(self):
        gold = [("FRA", 10), ("NRT", 20)]
        self.assertTrue(ev.same_relaxed([("FRA", 10), ("NRT", 20)], gold))

    def test_different_row_order(self):
        gold = [("FRA", 10), ("NRT", 20)]
        self.assertTrue(ev.same_relaxed([("NRT", 20), ("FRA", 10)], gold))

    def test_different_column_order(self):
        gold = [("FRA", 10), ("NRT", 20)]
        self.assertTrue(ev.same_relaxed([(10, "FRA"), (20, "NRT")], gold))

    def test_both_row_and_column_order_swapped(self):
        gold = [("FRA", 10), ("NRT", 20)]
        self.assertTrue(ev.same_relaxed([(20, "NRT"), (10, "FRA")], gold))

    def test_float_rounding_tolerance(self):
        self.assertTrue(ev.same_relaxed([(62.23,)], [(62.2,)]))
        self.assertFalse(ev.same_relaxed([(62.3,)], [(62.2,)]))
        self.assertTrue(ev.same_relaxed([(10.4,)], [(10,)]))
        self.assertFalse(ev.same_relaxed([(10.6,)], [(10,)]))

    def test_text_exact_and_case_sensitive(self):
        self.assertFalse(ev.same_relaxed([("fra",)], [("FRA",)]))

    def test_null_values_sort_and_compare_safely(self):
        gold = [(None, "A"), ("FRA", "B")]
        self.assertTrue(ev.same_relaxed([("FRA", "B"), (None, "A")], gold))
        self.assertFalse(ev.same_relaxed([(None, "A"), ("FRA", "B")], [("FRA", "B"), ("NRT", "A")]))

    def test_empty_sets(self):
        self.assertTrue(ev.same_relaxed([], []))
        self.assertFalse(ev.same_relaxed([], [(1,)]))

    def test_different_row_or_column_counts(self):
        self.assertFalse(ev.same_relaxed([("FRA",)], [("FRA",), ("NRT",)]))
        self.assertFalse(ev.same_relaxed([("FRA", 10, 99)], [("FRA", 10)]))


class TestSameStrict(unittest.TestCase):
    """Verify strict row-order, column-order, and tolerance matching."""

    def test_exact_match(self):
        gold = [("FRA", 10.0), ("NRT", 20.0)]
        self.assertTrue(ev.same_strict([("FRA", 10.0), ("NRT", 20.0)], gold))

    def test_swapped_row_order_fails(self):
        gold = [("FRA", 10), ("NRT", 20)]
        self.assertFalse(ev.same_strict([("NRT", 20), ("FRA", 10)], gold))

    def test_swapped_column_order_fails(self):
        gold = [("FRA", 10), ("NRT", 20)]
        self.assertFalse(ev.same_strict([(10, "FRA"), (20, "NRT")], gold))

    def test_numeric_tolerance(self):
        self.assertTrue(ev.same_strict([(10.005,)], [(10.0,)]))
        self.assertFalse(ev.same_strict([(10.02,)], [(10.0,)]))

    def test_null_equality(self):
        self.assertTrue(ev.same_strict([(None,)], [(None,)]))
        self.assertFalse(ev.same_strict([(None,)], [("FRA",)]))


class TestReadOnlyExecution(unittest.TestCase):
    """Verify ev.run executes SELECTs safely and blocks mutations/timeouts."""

    def test_valid_select_succeeds(self):
        status, rows, _ = ev.run(DB_PATH, "SELECT COUNT(*) FROM airports", timeout=5)
        self.assertEqual(status, "ok")
        self.assertEqual(rows, [(18,)])

    def test_write_and_ddl_statements_blocked(self):
        destructive_queries = [
            "DROP TABLE airports",
            "DELETE FROM airports",
            "UPDATE airports SET city = 'Hacked'",
            "INSERT INTO benchmark_meta VALUES ('x', 'y')",
            "CREATE TABLE evil (id INTEGER)",
            "ALTER TABLE airports ADD COLUMN hacked TEXT",
        ]
        for sql in destructive_queries:
            with self.subTest(sql=sql):
                status, _, _ = ev.run(DB_PATH, sql, timeout=5)
                self.assertEqual(status, "error")

    def test_stacked_drop_does_not_modify_database(self):
        ev.run(DB_PATH, "SELECT COUNT(*) FROM airports; DROP TABLE airports", timeout=5)
        status, rows, _ = ev.run(DB_PATH, "SELECT COUNT(*) FROM airports", timeout=5)
        self.assertEqual(status, "ok")
        self.assertEqual(rows, [(18,)])

    def test_runaway_query_times_out(self):
        cte = "WITH RECURSIVE r(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM r) SELECT COUNT(*) FROM r"
        status, _, _ = ev.run(DB_PATH, cte, timeout=0.05)
        self.assertEqual(status, "timeout")


if __name__ == "__main__":
    unittest.main()
