{{ config(materialized='view') }}

SELECT
    event_id::text             AS event_id,
    user_id::text              AS user_id,
    session_id::text           AS session_id,
    event_type,
    page_url,
    event_time::timestamp      AS event_time
FROM {{ source('raw', 'web_events') }}
WHERE event_id IS NOT NULL
