-- ============================================
-- Database Fix Script
-- Run this in phpMyAdmin SQL tab
-- ============================================

-- 1. Add is_published column to exam_attempts table (Fix Issue #1)
ALTER TABLE exam_attempts 
ADD COLUMN IF NOT EXISTS is_published BOOLEAN DEFAULT FALSE AFTER status,
ADD COLUMN IF NOT EXISTS published_at TIMESTAMP NULL AFTER is_published,
ADD COLUMN IF NOT EXISTS published_by VARCHAR(255) AFTER published_at;

-- 2. Add index for better performance
CREATE INDEX IF NOT EXISTS idx_exam_attempts_published ON exam_attempts(is_published);

-- 3. Verify the changes
SELECT 
    COLUMN_NAME, 
    DATA_TYPE, 
    IS_NULLABLE, 
    COLUMN_DEFAULT
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'exam_system' 
  AND TABLE_NAME = 'exam_attempts'
  AND COLUMN_NAME IN ('is_published', 'published_at', 'published_by');

-- ============================================
-- Verification Query
-- ============================================
SELECT 
    COUNT(*) as total_attempts,
    SUM(CASE WHEN is_published = 1 THEN 1 ELSE 0 END) as published_count,
    SUM(CASE WHEN is_published = 0 THEN 1 ELSE 0 END) as unpublished_count
FROM exam_attempts;
