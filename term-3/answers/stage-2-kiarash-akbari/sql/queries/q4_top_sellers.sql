-- Q4 top 20 sellers by revenue (price + freight), with mean approval-to-carrier
-- days and mean per-order review score. Same rules as sql/baseline/q4.
-- Step 1 (unchanged): rank sellers by revenue only (NOT EXISTS against the
-- tiny ix_orders_inactive) and keep 20.
-- Step 2 (2026-11-29): take the distinct (order, seller) pairs of those 20
-- sellers ONCE, sorted by order_id, and only then probe
-- ix_orders_dispatch_cover and ix_order_reviews_order_score. The previous
-- version (sql/rejected/q4-unsorted-probes-20261129/) probed orders once per
-- item, grouped the pairs in a hash table and then probed the reviews index
-- in hash order, i.e. ~19k random descents of a 99k-entry text index.
-- In order_id order consecutive probes hit the same index pages; the pairs
-- are deduplicated before the probes, so orders is probed per order, not
-- per item, and the per-order MAX() over item rows disappears.
-- The id columns are COLLATE "C" (001), so every probe and the sort compare
-- bytes, not locale rules, whatever the database's default collation is.
-- Assumption kept from the baseline: an order's review counts for each seller
-- in that order; freight is part of seller revenue.
WITH top_sellers AS MATERIALIZED (
    SELECT i.seller_id, SUM(i.price + i.freight_value) AS revenue
    FROM olist.order_items AS i
    WHERE NOT EXISTS (
        SELECT 1 FROM olist.orders AS x
        WHERE x.order_id = i.order_id
          AND x.order_status IN ('canceled', 'unavailable'))
    GROUP BY i.seller_id
    ORDER BY revenue DESC, i.seller_id
    LIMIT 20
), seller_orders AS MATERIALIZED (
    SELECT DISTINCT i.order_id, i.seller_id
    FROM top_sellers AS t
    JOIN olist.order_items AS i ON i.seller_id = t.seller_id
    ORDER BY i.order_id, i.seller_id
), seller_stats AS (
    SELECT s.seller_id, COUNT(*) AS seller_orders,
           AVG(EXTRACT(EPOCH FROM (o.order_delivered_carrier_date
                                   - o.order_approved_at)) / 86400.0)
               FILTER (WHERE o.order_delivered_carrier_date >= o.order_approved_at)
               AS mean_preparation_days,
           COUNT(*) FILTER (WHERE o.order_delivered_carrier_date >= o.order_approved_at)
               AS preparation_sample_orders,
           AVG(r.score) AS mean_review_score, COUNT(r.score) AS reviewed_orders
    FROM seller_orders AS s
    JOIN olist.orders AS o ON o.order_id = s.order_id
    CROSS JOIN LATERAL (
        SELECT AVG(v.review_score::numeric) AS score
        FROM olist.order_reviews AS v
        WHERE v.order_id = s.order_id
    ) AS r
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY s.seller_id
)
SELECT t.seller_id, t.revenue, s.seller_orders, s.mean_preparation_days,
       s.preparation_sample_orders, s.mean_review_score, s.reviewed_orders
FROM top_sellers AS t
JOIN seller_stats AS s ON s.seller_id = t.seller_id
ORDER BY t.revenue DESC, t.seller_id
;
