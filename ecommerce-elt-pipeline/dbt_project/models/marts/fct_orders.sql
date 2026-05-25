-- Order fact table with customer attributes joined for analysis convenience.
-- One row per order.
{{ config(materialized='table') }}

SELECT
    o.order_id,
    o.customer_id,
    c.customer_name,
    c.country,
    o.ordered_at,
    DATE(o.ordered_at)            AS order_date,
    o.order_amount,
    o.status,
    -- Days since signup at time of order
    DATE(o.ordered_at) - c.signup_date AS days_since_signup
FROM {{ ref('stg_orders') }} o
LEFT JOIN {{ ref('stg_customers') }} c USING (customer_id)
