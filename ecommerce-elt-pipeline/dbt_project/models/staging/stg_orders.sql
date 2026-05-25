-- Light cleanup of the raw orders table.
-- One row per order. Used by fct_orders and daily_revenue.
{{ config(materialized='view') }}

SELECT
    order_id::text                            AS order_id,
    customer_id::text                         AS customer_id,
    created_at::timestamp                     AS ordered_at,
    total_amount::numeric                     AS order_amount,
    LOWER(status)                             AS status
FROM {{ source('raw', 'orders') }}
WHERE order_id IS NOT NULL
  AND customer_id IS NOT NULL
