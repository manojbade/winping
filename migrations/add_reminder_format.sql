-- Add reminder_format column to users table
-- Date: 2026-02-14

ALTER TABLE users ADD COLUMN IF NOT EXISTS reminder_format VARCHAR(20) DEFAULT 'ai';

-- Update existing users to have default value
UPDATE users SET reminder_format = 'ai' WHERE reminder_format IS NULL;
