"""Requires TEST_DATABASE_URL pointing to an empty disposable PostgreSQL DB."""
import os
import unittest
from datetime import datetime
from decimal import Decimal
from pathlib import Path

import sqlalchemy as sa

SQL = Path(__file__).resolve().parents[1] / "sql"
FIXTURE = """
INSERT INTO olist.customers VALUES
(repeat('a',32), repeat('b',32), '00123', 'city', 'SP');
INSERT INTO olist.sellers VALUES (repeat('c',32), '00123', 'city', 'SP');
INSERT INTO olist.product_category_name_translation VALUES ('books', 'books');
INSERT INTO olist.products (product_id, product_category_name)
VALUES (repeat('d',32), 'books');
INSERT INTO olist.orders (order_id, customer_id, order_status,
order_purchase_timestamp, order_approved_at, order_delivered_carrier_date,
order_delivered_customer_date, order_estimated_delivery_date)
VALUES (repeat('e',32), repeat('a',32), 'delivered', '2018-01-01',
'2018-01-02', '2018-01-04', '2018-01-11 12:00', '2018-01-10');
INSERT INTO olist.order_items VALUES
(repeat('e',32), 1, repeat('d',32), repeat('c',32), '2018-01-05', 10, 1),
(repeat('e',32), 2, repeat('d',32), repeat('c',32), '2018-01-05', 20, 2);
INSERT INTO olist.payments VALUES
(repeat('e',32), 1, 'credit_card', 2, 10),
(repeat('e',32), 2, 'voucher', 1, 23);
INSERT INTO olist.order_reviews
(review_id, order_id, review_score, review_creation_date) VALUES
(repeat('f',32), repeat('e',32), 1, '2018-01-12'),
(repeat('0',32), repeat('e',32), 5, '2018-01-13');
"""

# Rows that exercise the filters the rewrites must keep: a canceled order
# (excluded everywhere), a second month and seller, a NULL category, an order
# without review and an order paid in two installments plans.
SECOND_MONTH = """
INSERT INTO olist.sellers VALUES (repeat('9',32), '00456', 'city', 'RJ');
INSERT INTO olist.products (product_id, product_category_name)
VALUES (repeat('8',32), NULL);
INSERT INTO olist.orders (order_id, customer_id, order_status,
order_purchase_timestamp, order_approved_at, order_delivered_carrier_date,
order_delivered_customer_date, order_estimated_delivery_date) VALUES
(repeat('1',32), repeat('a',32), 'delivered', '2018-02-03', '2018-02-03',
 '2018-02-06', '2018-02-08', '2018-02-20'),
(repeat('2',32), repeat('a',32), 'canceled', '2018-02-04', NULL, NULL, NULL,
 '2018-02-20'),
(repeat('3',32), repeat('a',32), 'shipped', '2018-03-01', '2018-03-01',
 '2018-03-05', NULL, '2018-03-20');
INSERT INTO olist.order_items VALUES
(repeat('1',32), 1, repeat('8',32), repeat('9',32), '2018-02-05', 50, 5),
(repeat('1',32), 2, repeat('d',32), repeat('c',32), '2018-02-05', 7, 1),
(repeat('2',32), 1, repeat('d',32), repeat('9',32), '2018-02-05', 999, 9),
(repeat('3',32), 1, repeat('d',32), repeat('9',32), '2018-03-05', 15, 3);
INSERT INTO olist.payments VALUES
(repeat('1',32), 1, 'credit_card', 6, 40),
(repeat('1',32), 2, 'credit_card', 6, 23),
(repeat('2',32), 1, 'boleto', 1, 1008),
(repeat('3',32), 1, 'credit_card', 3, 18);
INSERT INTO olist.order_reviews
(review_id, order_id, review_score, review_creation_date) VALUES
(repeat('7',32), repeat('1',32), 4, '2018-02-09');
"""

# Q4 needs more than 20 sellers to exercise its LIMIT: 25 generated sellers plus
# two tied at the top (same revenue, the seller_id tie-break decides), orders
# with several items of one seller, orders shared by two sellers, 0/1/2 reviews
# per order, canceled and unavailable orders, NULL and negative preparation.
Q4_MANY_SELLERS = """
INSERT INTO olist.sellers
SELECT md5('seller' || g), '00123', 'city', 'SP' FROM generate_series(1, 27) AS g;
INSERT INTO olist.orders (order_id, customer_id, order_status,
order_purchase_timestamp, order_approved_at, order_delivered_carrier_date,
order_delivered_customer_date, order_estimated_delivery_date)
SELECT md5('order' || g), repeat('a',32),
       CASE WHEN g % 11 = 0 THEN 'canceled' WHEN g % 13 = 0 THEN 'unavailable'
            ELSE 'delivered' END,
       TIMESTAMP '2018-01-01' + g * INTERVAL '1 day',
       CASE WHEN g % 7 = 0 THEN NULL
            ELSE TIMESTAMP '2018-01-02' + g * INTERVAL '1 day' END,
       CASE WHEN g % 6 = 0 THEN NULL
            WHEN g % 9 = 0 THEN TIMESTAMP '2018-01-01' + g * INTERVAL '1 day'
            ELSE TIMESTAMP '2018-01-02 07:30' + g * INTERVAL '1 day'
                 + (g % 5) * INTERVAL '1 day' END,
       TIMESTAMP '2018-01-12' + g * INTERVAL '1 day',
       TIMESTAMP '2018-01-15' + g * INTERVAL '1 day'
FROM generate_series(1, 90) AS g;
INSERT INTO olist.order_items
SELECT md5('order' || g), k, repeat('d',32), md5('seller' || ((g * k) % 25 + 1)),
       TIMESTAMP '2018-01-05' + g * INTERVAL '1 day', (g * 7) % 50 + k, g % 4
FROM generate_series(1, 90) AS g, generate_series(1, 1 + g % 3) AS k;
INSERT INTO olist.orders (order_id, customer_id, order_status,
order_purchase_timestamp, order_approved_at, order_delivered_carrier_date,
order_delivered_customer_date, order_estimated_delivery_date)
SELECT md5('tie' || g), repeat('a',32), 'delivered', '2018-05-01', '2018-05-01',
       '2018-05-03', '2018-05-06', '2018-05-10'
FROM generate_series(26, 27) AS g;
INSERT INTO olist.order_items
SELECT md5('tie' || g), 1, repeat('d',32), md5('seller' || g), '2018-05-02', 900, 100
FROM generate_series(26, 27) AS g;
INSERT INTO olist.order_reviews
(review_id, order_id, review_score, review_creation_date)
SELECT md5('review' || g), md5('order' || g), g % 5 + 1,
       TIMESTAMP '2018-06-01'
FROM generate_series(1, 90) AS g WHERE g % 4 <> 0
UNION ALL
SELECT md5('second' || g), md5('order' || g), (g + 2) % 5 + 1,
       TIMESTAMP '2018-06-02'
FROM generate_series(1, 90) AS g WHERE g % 4 <> 0 AND g % 3 = 0;
"""

QUERIES = (
    "q1_monthly_category_sales.sql",
    "q2_delivery_by_state_month.sql",
    "q3_delay_and_satisfaction.sql",
    "q4_top_sellers.sql",
    "q5_payment_distribution.sql",
)


def rounded(rows):
    """Rows with floats rounded to 12 significant digits (CORR summation order)."""
    return [
        {key: float(f"{value:.12g}") if isinstance(value, float) else value
         for key, value in row.items()}
        for row in rows
    ]


@unittest.skipUnless(os.environ.get("TEST_DATABASE_URL"), "TEST_DATABASE_URL is not set")
class PostgresIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.engine = sa.create_engine(os.environ["TEST_DATABASE_URL"])
        self.addCleanup(self.engine.dispose)
        if self.engine.dialect.name != "postgresql":
            self.fail("Integration tests require PostgreSQL")
        self.conn = self.engine.connect()
        self.addCleanup(self.conn.close)
        self.tx = self.conn.begin()
        self.addCleanup(self.tx.rollback)
        if self.conn.scalar(sa.text("SELECT EXISTS (SELECT 1 FROM pg_namespace WHERE nspname = :name)"), {"name": "olist"}):
            self.fail("Refusing to run: olist schema already exists; use an empty disposable database")
        for filename in (
            "001_create_olist_schema.sql",
            "002_analytical_views.sql",
            "003_functions_and_snapshots.sql",
            "004_performance_indexes.sql",
        ):
            self.conn.execute(sa.text((SQL / filename).read_text(encoding="utf-8")))
        self.conn.execute(sa.text(FIXTURE))
        for filename in (
            "005_q4_seller_snapshot.sql",
            "006_q5_payment_snapshot.sql",
            "007_q1_monthly_category_snapshot.sql",
            "008_q3_delay_satisfaction_snapshot.sql",
        ):
            self.conn.execute(
                sa.text((SQL / filename).read_text(encoding="utf-8"))
            )

    def query(self, filename, folder="queries"):
        statement = sa.text((SQL / folder / filename).read_text(encoding="utf-8"))
        return self.conn.execute(statement).mappings().all()

    def add_second_month(self):
        """A canceled order, a second category/month and a multi-payment order."""
        self.conn.execute(sa.text(SECOND_MONTH))

    def refresh(self):
        self.conn.execute(sa.text("CALL olist.refresh_monthly_category_snapshot(CAST(:month AS date))"), {"month": "2018-01-15"})

    def snapshot(self):
        return self.conn.execute(sa.text("SELECT month_start, product_category_name, sales_value, order_count, average_order_value FROM olist.monthly_category_snapshot ORDER BY month_start, product_category_name NULLS LAST")).all()

    def test_function_calendar_day_signs(self):
        statement = sa.text("SELECT olist.delivery_delay_days(:actual, :promised)")
        for day, expected in ((9, -1), (10, 0), (11, 1)):
            with self.subTest(day=day):
                actual = datetime(2018, 1, day, 23, 59)
                value = self.conn.scalar(statement, {"actual": actual, "promised": datetime(2018, 1, 10)})
                self.assertEqual(value, expected)

    def test_function_null(self):
        self.assertIsNone(self.conn.scalar(sa.text("SELECT olist.delivery_delay_days(NULL::timestamp, '2018-01-10'::timestamp)")))

    def test_q1_no_item_or_review_multiplication(self):
        rows = self.query("q1_monthly_category_sales.sql")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["sales_value"], Decimal("33"))
        self.assertEqual(rows[0]["unique_orders"], 1)
        self.assertEqual(rows[0]["average_order_value"], Decimal("33"))

    def test_q2_late_ratio(self):
        rows = self.query("q2_delivery_by_state_month.sql")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["customer_state"], "SP")
        self.assertEqual(rows[0]["delivered_orders"], 1)
        self.assertEqual(rows[0]["late_orders"], 1)
        self.assertEqual(rows[0]["late_ratio"], Decimal("1"))

    def test_q3_review_grain(self):
        rows = self.query("q3_delay_and_satisfaction.sql")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["bucket"], 1)
        self.assertEqual(rows[0]["reviewed_orders"], 1)
        self.assertEqual(rows[0]["mean_review_score"], Decimal("3"))

    def test_q4_seller_grain(self):
        rows = self.query("q4_top_sellers.sql")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["revenue"], Decimal("33"))
        self.assertEqual(rows[0]["seller_orders"], 1)
        self.assertEqual(rows[0]["mean_preparation_days"], Decimal("2"))
        self.assertEqual(rows[0]["mean_review_score"], Decimal("3"))

    def test_q5_payment_shares(self):
        rows = self.query("q5_payment_distribution.sql")
        self.assertEqual(len(rows), 2)
        self.assertEqual(sum(r["payment_record_share"] for r in rows), Decimal("1"))
        self.assertEqual(sum(r["paid_value"] for r in rows), Decimal("33"))
        self.assertTrue(all(r["correlation_orders"] == 1 for r in rows))
        self.assertTrue(all(r["installment_value_correlation"] is None for r in rows))

    def test_procedure_idempotency(self):
        self.refresh()
        before = self.snapshot()
        self.assertEqual(len(before), 1)
        self.refresh()
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(before[0][2], Decimal("33"))

    def test_procedure_mid_insert_failure_restores_previous_snapshot(self):
        self.refresh()
        before = self.snapshot()
        self.conn.execute(sa.text("""
CREATE FUNCTION olist.reject_snapshot_insert() RETURNS trigger
LANGUAGE plpgsql AS $$ BEGIN
RAISE EXCEPTION 'intentional test failure' USING ERRCODE = 'P0001';
END; $$;
CREATE TRIGGER reject_snapshot_insert BEFORE INSERT
ON olist.monthly_category_snapshot FOR EACH ROW
EXECUTE FUNCTION olist.reject_snapshot_insert();
"""))
        with self.assertRaises(sa.exc.DBAPIError):
            with self.conn.begin_nested():
                self.refresh()
        self.assertEqual(self.snapshot(), before)

    def test_every_optimized_query_returns_the_baseline_rows(self):
        self.add_second_month()
        self.conn.execute(sa.text(
            "CALL olist.refresh_monthly_category_snapshot_range("
            "CAST(:first AS date), CAST(:last AS date))"),
            {"first": "2018-01-01", "last": "2018-02-01"})
        for filename in QUERIES:
            with self.subTest(query=filename):
                self.assertEqual(rounded(self.query(filename)),
                                 rounded(self.query(filename, "baseline")))

    def test_q4_rewrite_keeps_the_rows_of_the_baseline_and_previous_version(self):
        """2026-11-29 rewrite (sorted, deduplicated probes): same 20 rows as
        sql/baseline/ and as the version it replaced, on data with more than
        20 sellers, a tie at the top, multi-item and multi-seller orders,
        orders with 0, 1 and 2 reviews and inactive orders."""
        self.add_second_month()
        self.conn.execute(sa.text(Q4_MANY_SELLERS))
        shape = self.conn.execute(sa.text("""
            SELECT
              (SELECT COUNT(DISTINCT seller_id) FROM olist.order_items) AS sellers,
              (SELECT COUNT(*) FROM (SELECT order_id FROM olist.order_items
                 GROUP BY order_id HAVING COUNT(DISTINCT seller_id) > 1) m) AS shared,
              (SELECT COUNT(*) FROM (SELECT order_id, seller_id FROM olist.order_items
                 GROUP BY 1, 2 HAVING COUNT(*) > 1) d) AS multi_item,
              (SELECT COUNT(*) FROM (SELECT order_id FROM olist.order_reviews
                 GROUP BY order_id HAVING COUNT(*) > 1) r) AS twice_reviewed
        """)).mappings().one()
        self.assertGreater(shape["sellers"], 20)
        self.assertGreater(shape["shared"], 0)
        self.assertGreater(shape["multi_item"], 0)
        self.assertGreater(shape["twice_reviewed"], 0)
        current = rounded(self.query("q4_top_sellers.sql"))
        self.assertEqual(len(current), 20)
        self.assertEqual(current[0]["revenue"], current[1]["revenue"])
        self.assertLess(current[0]["seller_id"], current[1]["seller_id"])
        self.assertEqual(current, rounded(self.query("q4_top_sellers.sql", "baseline")))
        self.assertEqual(current, rounded(self.query(
            "q4_top_sellers.sql", "rejected/q4-unsorted-probes-20261129")))

    def test_id_columns_compare_bytes_not_locale_rules(self):
        """001 declares every 32-character id COLLATE "C" (Q4/Q5 probe speed on
        a database whose default collation is a locale one)."""
        rows = self.conn.execute(sa.text("""
            SELECT c.table_name, c.column_name, c.collation_name
            FROM information_schema.columns AS c
            JOIN information_schema.tables AS t
              ON t.table_schema = c.table_schema AND t.table_name = c.table_name
            WHERE c.table_schema = 'olist' AND t.table_type = 'BASE TABLE'
              AND c.data_type = 'character varying'
              AND c.character_maximum_length = 32
            ORDER BY 1, 2""")).all()
        self.assertEqual(len(rows), 12)
        for table, column, collation in rows:
            with self.subTest(column=f"{table}.{column}"):
                self.assertEqual(collation, "C")

    def test_q1_hybrid_is_correct_with_an_empty_partial_and_full_snapshot(self):
        self.add_second_month()
        expected = self.query("q1_monthly_category_sales.sql", "baseline")
        self.assertEqual(len(expected), 4)
        for last in (None, "2018-01-01", "2018-03-01"):
            with self.subTest(snapshot_through=last):
                self.conn.execute(sa.text("DELETE FROM olist.monthly_category_snapshot"))
                if last is not None:
                    self.conn.execute(sa.text(
                        "CALL olist.refresh_monthly_category_snapshot_range("
                        "CAST(:first AS date), CAST(:last AS date))"),
                        {"first": "2018-01-01", "last": last})
                self.assertEqual(self.query("q1_monthly_category_sales.sql"), expected)

    def test_q4_and_q5_exclude_canceled_orders(self):
        self.add_second_month()
        sellers = {row["seller_id"]: row for row in self.query("q4_top_sellers.sql")}
        self.assertEqual(sellers["9" * 32]["revenue"], Decimal("73"))
        self.assertEqual(sellers["9" * 32]["seller_orders"], 2)
        self.assertEqual(sellers["9" * 32]["reviewed_orders"], 1)
        types = {row["payment_type"] for row in self.query("q5_payment_distribution.sql")}
        self.assertNotIn("boleto", types)

    def test_range_procedure_is_idempotent_and_validates_its_bounds(self):
        self.add_second_month()
        statement = sa.text(
            "CALL olist.refresh_monthly_category_snapshot_range("
            "CAST(:first AS date), CAST(:last AS date))")
        self.conn.execute(statement, {"first": "2018-01-20", "last": "2018-03-02"})
        once = self.snapshot()
        self.conn.execute(statement, {"first": "2018-01-01", "last": "2018-03-01"})
        self.assertEqual(self.snapshot(), once)
        self.assertEqual(len(once), 4)
        for first, last in ((None, "2018-01-01"), ("2018-03-01", "2018-01-01")):
            with self.subTest(first=first, last=last):
                with self.assertRaises(sa.exc.DBAPIError):
                    with self.conn.begin_nested():
                        self.conn.execute(statement, {"first": first, "last": last})
        self.assertEqual(self.snapshot(), once)

    def test_snapshot_grain_guard_rejects_a_duplicate_null_category(self):
        self.add_second_month()
        self.conn.execute(sa.text(
            "CALL olist.refresh_monthly_category_snapshot(CAST(:m AS date))"),
            {"m": "2018-02-01"})
        with self.assertRaises(sa.exc.IntegrityError):
            with self.conn.begin_nested():
                self.conn.execute(sa.text(
                    "INSERT INTO olist.monthly_category_snapshot "
                    "SELECT * FROM olist.monthly_category_snapshot "
                    "WHERE product_category_name IS NULL"))


if __name__ == "__main__":
    unittest.main()
