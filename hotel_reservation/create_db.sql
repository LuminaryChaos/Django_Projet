-- ============================================================
--  HotelReserve – MySQL Database Setup
--  Run with: mysql -u root -p < create_db.sql
-- ============================================================

-- Drop the database if it already exists (clean slate)
DROP DATABASE IF EXISTS gestionhotel;

-- Create the database with full Unicode support
CREATE DATABASE gestionhotel
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

-- Confirm creation
SELECT SCHEMA_NAME AS 'Database', DEFAULT_CHARACTER_SET_NAME AS 'Charset', DEFAULT_COLLATION_NAME AS 'Collation'
FROM information_schema.SCHEMATA
WHERE SCHEMA_NAME = 'gestionhotel';
