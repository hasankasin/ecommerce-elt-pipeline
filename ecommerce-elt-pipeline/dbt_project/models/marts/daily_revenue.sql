-- Daily aggregated revenue for dashboarding.
-- One row per day.
{{ config(materialized='table') }}

SELECT
    order_date,
    COUNT(*)                       AS n_orders,
    COUNT(DISTINCT customer_id)    AS n_unique_customers,
    SUM(order_amount)              AS total_revenue,
    AVG(order_amount)              AS avg_order_value
FROM {{ ref('fct_orders') }}
WHERE status != 'cancelled'
GROUP BY order_date
ORDER BY order_date
