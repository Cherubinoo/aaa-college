-- ============================================
-- FIX ALL 4 ISSUES
-- Run in phpMyAdmin SQL tab
-- ============================================

-- ISSUE 4: Check email_logs table exists
CREATE TABLE IF NOT EXISTS email_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    recipient_email VARCHAR(255) NOT NULL,
    subject VARCHAR(500),
    body TEXT,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    exam_id INT,
    attempt_id INT,
    status VARCHAR(50) DEFAULT 'sent',
    FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE SET NULL,
    FOREIGN KEY (attempt_id) REFERENCES exam_attempts(id) ON DELETE SET NULL,
    INDEX idx_recipient (recipient_email),
    INDEX idx_exam (exam_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Check email logs
SELECT * FROM email_logs ORDER BY id DESC LIMIT 10;

-- If no email logs, check if table was created
SHOW TABLES LIKE 'email_logs';

-- Verification
SELECT TABLE_NAME FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = 'exam_system' AND TABLE_NAME = 'email_logs';
