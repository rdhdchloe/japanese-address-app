-- Create database if not exists
SELECT 'CREATE DATABASE japanese_address'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'japanese_address');
