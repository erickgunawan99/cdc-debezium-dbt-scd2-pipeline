
      
  
    

create or replace transient table CDC_DEMO.SNAPSHOT.dim_user_scd2
    
    
    
    as (
    

    select *,
        md5(coalesce(cast(booking_id as varchar ), '')
         || '|' || coalesce(cast(updated_at as varchar ), '')
        ) as dbt_scd_id,
        updated_at as dbt_updated_at,
        updated_at as dbt_valid_from,
        
  
  coalesce(nullif(updated_at, updated_at), null)
  as dbt_valid_to
from (
        



-- Note: We exclude 'd' (delete) operations because:
-- 1. Delete events have 'after' = null (no column data)
-- 2. invalidate_hard_deletes=True will automatically detect missing records
--    and close them by setting dbt_valid_to
-- 3. This keeps historical data intact even after deletion

SELECT
  *
FROM CDC_DEMO.RAW.vw_booking_parsed
WHERE operation IN ('c', 'u', 'r')  -- create, update, read (exclude 'd' = delete)
  AND booking_id IS NOT NULL

    ) sbq



    )
;


  
  