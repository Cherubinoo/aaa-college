-- Add evaluation columns to candidates table
ALTER TABLE candidates 
ADD COLUMN IF NOT EXISTS status VARCHAR(20) DEFAULT 'pending',
ADD COLUMN IF NOT EXISTS evaluation_remarks TEXT,
ADD COLUMN IF NOT EXISTS evaluated_by VARCHAR(100),
ADD COLUMN IF NOT EXISTS evaluated_at DATETIME;

-- Add evaluation columns to exam_attempts table
ALTER TABLE exam_attempts
ADD COLUMN IF NOT EXISTS evaluation_status VARCHAR(20) DEFAULT 'pending',
ADD COLUMN IF NOT EXISTS evaluation_remarks TEXT,
ADD COLUMN IF NOT EXISTS evaluated_by VARCHAR(100),
ADD COLUMN IF NOT EXISTS evaluated_at DATETIME;

-- Create index for better performance
CREATE INDEX IF NOT EXISTS idx_candidates_status ON candidates(status);
CREATE INDEX IF NOT EXISTS idx_exam_attempts_evaluation ON exam_attempts(evaluation_status);
