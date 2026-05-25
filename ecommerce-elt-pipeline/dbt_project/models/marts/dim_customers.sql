-- Customer dimension with derived lifetime metrics.
-- One row per customer.
{{ config(materialized='table') }}

WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS n_orders,
        SUM(order_amount) AS lifetime_spend,
        MIN(ordered_at) AS first_order_at,
        MAX(ordered_at) AS last_order_at
    FROM {{ ref('stg_orders') }}
    WHERE status != 'cancelled'
    GROUP BY customer_id
)

SELECT
    c.customer_id,
    c.customer_name,
    c.email,
    c.country,
    c.signup_date,
    c.signup_month,
    COALESCE(o.n_orders, 0)         AS n_orders,
    COALESCE(o.lifetime_spend, 0)   AS lifetime_spend,
    o.first_order_at,
    o.last_order_at,
    CASE
        WHEN o.n_orders IS NULL          THEN 'never_ordered'
        WHEN o.n_orders = 1               THEN 'one_time'
        WHEN o.n_orders BETWEEN 2 AND 5   THEN 'repeat'
        ELSE                                   'loyal'
    END AS customer_segment
FROM {{ ref('stg_customers') }} c
LEFT JOIN customer_orders o USING (customer_id)
