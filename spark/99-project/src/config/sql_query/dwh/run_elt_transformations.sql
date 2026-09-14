-- Optimize memory to avoid disk spilling
SET work_mem = '1GB';

-- 1. Upsert into dim_device
INSERT INTO silver.dim_device (device_id, user_id_db, ip_address, user_agent, screen_resolution)
SELECT DISTINCT ON (raw_payload ->> 'device_id')
    raw_payload ->> 'device_id',
    raw_payload ->> 'user_id_db',
    raw_payload ->> 'ip',
    raw_payload ->> 'user_agent',
    raw_payload ->> 'resolution'
FROM bronze.raw_events
WHERE raw_payload ->> 'collection' = 'view_product_detail'
ON CONFLICT (device_id) DO UPDATE SET
    ip_address = EXCLUDED.ip_address,
    user_agent = EXCLUDED.user_agent;

-- 2. Upsert into dim_product
INSERT INTO silver.dim_product (product_id)
SELECT DISTINCT raw_payload ->> 'product_id'
FROM bronze.raw_events
WHERE raw_payload ->> 'collection' = 'view_product_detail'
ON CONFLICT (product_id) DO NOTHING;

-- 3. Insert into fact_product_view
INSERT INTO silver.fact_product_view (
    view_id, mongo_object_id, device_id, product_id, 
    view_timestamp, store_id, current_url, is_recommendation, selected_options
)
SELECT 
    raw_payload ->> 'id' AS view_id,
    raw_payload ->> '_id' AS mongo_object_id,
    raw_payload ->> 'device_id' AS device_id,
    raw_payload ->> 'product_id' AS product_id,
    TO_TIMESTAMP((raw_payload ->> 'time_stamp')::numeric) AS view_timestamp,
    raw_payload ->> 'store_id' AS store_id,
    raw_payload ->> 'current_url' AS current_url,
    (raw_payload ->> 'recommendation')::BOOLEAN AS is_recommendation,
    raw_payload -> 'option' AS selected_options
FROM bronze.raw_events
WHERE raw_payload ->> 'collection' = 'view_product_detail'
ON CONFLICT (view_id) DO NOTHING;

-- 4. Refresh Materialized View
REFRESH MATERIALIZED VIEW gold.mart_daily_product_views;
