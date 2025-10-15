-- ============================================
-- SQL FIX FOR ALL 5 ISSUES
-- Run this in phpMyAdmin SQL tab
-- ============================================

-- ISSUE 1 & 2 & 3: Submissions not showing
-- ============================================

-- Step 1: Check current exam_attempts status
SELECT 
    id,
    exam_id,
    candidate_username,
    status,
    end_time,
    score,
    is_published
FROM exam_attempts
ORDER BY id DESC
LIMIT 10;

-- Step 2: Mark all attempts with end_time as completed
UPDATE exam_attempts 
SET status = 'completed' 
WHERE end_time IS NOT NULL 
  AND status != 'completed';

-- Step 3: Set default is_published = 0 for all existing attempts
UPDATE exam_attempts 
SET is_published = 0 
WHERE is_published IS NULL;

-- Step 4: Verify the fix
SELECT 
    COUNT(*) as total_attempts,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
    SUM(CASE WHEN status = 'in_progress' THEN 1 ELSE 0 END) as in_progress,
    SUM(CASE WHEN is_published = 1 THEN 1 ELSE 0 END) as published,
    SUM(CASE WHEN is_published = 0 THEN 1 ELSE 0 END) as unpublished
FROM exam_attempts;

-- ============================================
-- VERIFICATION QUERIES
-- ============================================

-- Check submissions that should appear in admin panel
SELECT 
    ea.id as attempt_id,
    ea.exam_id,
    ea.candidate_username,
    ea.candidate_name,
    ea.score,
    ea.percentage,
    ea.status,
    ea.is_published,
    ea.end_time,
    e.title as exam_title
FROM exam_attempts ea
JOIN exams e ON ea.exam_id = e.id
WHERE ea.status = 'completed'
ORDER BY ea.end_time DESC;

-- Check if there are any attempts at all
SELECT COUNT(*) as total_attempts FROM exam_attempts;

-- Check exam allocations
SELECT 
    ea.id,
    ea.exam_id,
    ea.candidate_username,
    e.title as exam_title,
    ea.is_active
FROM exam_allocations ea
JOIN exams e ON ea.exam_id = e.id;

-- ============================================
-- ADDITIONAL FIX: Ensure all columns exist
-- ============================================

-- Add is_published column if missing (safe - won't error if exists)
ALTER TABLE exam_attempts 
ADD COLUMN IF NOT EXISTS is_published BOOLEAN DEFAULT FALSE;

-- Add published_at column if missing
ALTER TABLE exam_attempts 
ADD COLUMN IF NOT EXISTS published_at TIMESTAMP NULL;

-- Add published_by column if missing
ALTER TABLE exam_attempts 
ADD COLUMN IF NOT EXISTS published_by VARCHAR(255);

-- Add index for performance
CREATE INDEX IF NOT EXISTS idx_exam_attempts_status ON exam_attempts(status);
CREATE INDEX IF NOT EXISTS idx_exam_attempts_published ON exam_attempts(is_published);

-- ============================================
-- FINAL VERIFICATION
-- ============================================

-- Show table structure
DESCRIBE exam_attempts;

-- Show sample data
SELECT * FROM exam_attempts LIMIT 3;

-- Count by status
SELECT 
    status,
    COUNT(*) as count
FROM exam_attempts
GROUP BY status;

-- ============================================
-- SUCCESS MESSAGE
-- ============================================

SELECT '✅ SQL FIX COMPLETE!' as message,
       'Restart Flask app and check admin/submissions page' as next_step;
