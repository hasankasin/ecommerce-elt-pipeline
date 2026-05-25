{{ config(materialized='view') }}

SELECT
    product_id::text       AS product_id,
    name                   AS product_name,
    category,
    category_id::text      AS category_id,
    price::numeric         AS price,
    in_stock::boolean      AS in_stock
FROM {{ source('raw', 'products') }}
WHERE product_id IS NOT NULL
