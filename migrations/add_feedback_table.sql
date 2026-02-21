-- Add feedback table for user feedback collection
-- Date: 2026-02-16

CREATE TABLE IF NOT EXISTS feedback (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    feedback_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Create index for faster queries by user
CREATE INDEX IF NOT EXISTS idx_feedback_user_id ON feedback(user_id);

-- Create index for sorting by created_at
CREATE INDEX IF NOT EXISTS idx_feedback_created_at ON feedback(created_at DESC);
