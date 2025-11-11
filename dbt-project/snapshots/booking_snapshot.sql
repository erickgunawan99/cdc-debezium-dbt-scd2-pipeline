-- This dbt snapshot creates SCD Type 2 from the raw parsed data

{% snapshot BOOKING_SCD2 %}

{{
    config(
      target_schema='SNAPSHOT',
      unique_key='booking_id',
      strategy='timestamp',
      updated_at='updated_at',
      invalidate_hard_deletes=True
    )
}}

--  exclude 'd' (delete) operations because:
-- 1. Delete events have 'after' = null (no column data)
-- 2. invalidate_hard_deletes=True will automatically detect missing records
--    and close them by setting dbt_valid_to
-- 3. This keeps historical data intact even after deletion

SELECT
  *
FROM {{ source('raw', 'vw_booking_parsed') }}
WHERE operation IN ('c', 'u', 'r')  -- create, update, read (exclude 'd' = delete)
  AND booking_id IS NOT NULL

{% endsnapshot %}