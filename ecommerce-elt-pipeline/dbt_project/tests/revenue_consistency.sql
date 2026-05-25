-- Custom test: total daily_revenue should equal total fct_orders amount
-- (after excluding cancelled). Catches double-counting bugs.

WITH daily_sum AS (
    SELECT SUM(total_revenue) AS total FROM {{ ref('daily_revenue') }}
),
order_sum AS (
    SELECT SUM(order_amount) AS total
    FROM {{ ref('fct_orders') }}
    WHERE status != 'cancelled'
)

SELECT 'mismatch' AS issue,
       daily_sum.total AS daily_total,
       order_sum.total AS order_total
FROM daily_sum, order_sum
WHERE ABS(daily_sum.total - order_sum.total) > 0.01
