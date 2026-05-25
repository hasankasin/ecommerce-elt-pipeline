{{ config(materialized='view') }}

SELECT
    customer_id::text                           AS customer_id,
    name                                        AS customer_name,
    email,
    country,
    signup_date::date                           AS signup_date,
    DATE_TRUNC('month', signup_date::date)::date AS signup_month
FROM {{ source('raw', 'customers') }}
WHERE customer_id IS NOT NULL
