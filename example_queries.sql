-- Example SQL queries for your ORBT dashboard database
-- Run these in sqlite3 or any SQLite tool after extraction

-- ============================================================
-- GETTING STARTED
-- ============================================================

-- See all tables in your database
SELECT name
FROM sqlite_master
WHERE type='table'
ORDER BY name;

-- View metadata about all extracted queries
SELECT query_id, query_name, table_name, row_count, last_updated
FROM query_metadata
ORDER BY last_updated DESC;

-- ============================================================
-- EXPLORING YOUR DATA
-- ============================================================

-- Count total rows in each table
SELECT
    query_name,
    table_name,
    row_count,
    datetime(last_updated) as last_updated
FROM query_metadata
ORDER BY row_count DESC;

-- Check when data was last extracted
SELECT
    query_name,
    datetime(last_updated) as extracted_at,
    round((julianday('now') - julianday(last_updated)) * 24, 1) as hours_ago
FROM query_metadata
ORDER BY last_updated DESC;

-- ============================================================
-- SAMPLE DATA QUERIES (customize based on your actual tables)
-- ============================================================

-- View sample from wallet tracking data
SELECT *
FROM total_wallet_tracked
LIMIT 10;

-- Count active wallets (example - adjust based on actual columns)
SELECT COUNT(DISTINCT wallet_address) as unique_wallets
FROM total_wallet_tracked;

-- ============================================================
-- COMBINING DATA FROM MULTIPLE TABLES
-- ============================================================

-- Example: Join wallet data with DEX activity (adjust table/column names)
-- SELECT
--     w.wallet_address,
--     w.wallet_age,
--     d.total_volume_usd,
--     d.total_transactions
-- FROM total_wallet_tracked w
-- LEFT JOIN dex_activity d ON w.wallet_address = d.wallet_address
-- LIMIT 100;

-- ============================================================
-- ANALYZING TRENDS
-- ============================================================

-- Example: Group by date to see trends (adjust based on actual columns)
-- SELECT
--     DATE(transaction_date) as date,
--     COUNT(*) as transaction_count,
--     SUM(volume_usd) as total_volume
-- FROM dex_activity
-- GROUP BY DATE(transaction_date)
-- ORDER BY date DESC
-- LIMIT 30;

-- ============================================================
-- FINDING TOP PERFORMERS
-- ============================================================

-- Example: Top wallets by volume (adjust based on actual columns)
-- SELECT
--     wallet_address,
--     SUM(volume_usd) as total_volume,
--     COUNT(*) as transaction_count
-- FROM dex_activity
-- GROUP BY wallet_address
-- ORDER BY total_volume DESC
-- LIMIT 20;

-- ============================================================
-- DATA QUALITY CHECKS
-- ============================================================

-- Check for NULL values in important columns
-- SELECT
--     COUNT(*) as total_rows,
--     COUNT(wallet_address) as non_null_wallets,
--     COUNT(*) - COUNT(wallet_address) as null_wallets
-- FROM total_wallet_tracked;

-- Identify duplicate records (example)
-- SELECT
--     wallet_address,
--     COUNT(*) as occurrences
-- FROM total_wallet_tracked
-- GROUP BY wallet_address
-- HAVING COUNT(*) > 1;

-- ============================================================
-- EXPORT DATA TO CSV
-- ============================================================

-- In sqlite3 command line, you can export results:
-- .headers on
-- .mode csv
-- .output wallets.csv
-- SELECT * FROM total_wallet_tracked;
-- .output stdout

-- ============================================================
-- CUSTOM ANALYSIS EXAMPLES
-- ============================================================

-- Calculate percentiles (example with volume)
-- WITH ranked_data AS (
--     SELECT
--         volume_usd,
--         NTILE(100) OVER (ORDER BY volume_usd) as percentile
--     FROM dex_activity
-- )
-- SELECT
--     percentile,
--     MIN(volume_usd) as min_volume,
--     MAX(volume_usd) as max_volume
-- FROM ranked_data
-- GROUP BY percentile
-- ORDER BY percentile;

-- ============================================================
-- NOTES
-- ============================================================
-- 1. These are example queries - adjust table and column names to match your actual data
-- 2. Use 'PRAGMA table_info(table_name);' to see columns in each table
-- 3. All tables include an 'extracted_at' timestamp column
-- 4. The query_metadata table tracks all your extractions

-- View structure of a specific table:
-- PRAGMA table_info(total_wallet_tracked);
