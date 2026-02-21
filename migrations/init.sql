-- WinPing initial schema

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    phone_number VARCHAR(20) UNIQUE NOT NULL,
    phone_verified BOOLEAN DEFAULT FALSE,
    verification_code VARCHAR(6),
    verification_expires_at TIMESTAMP,
    timezone VARCHAR(50) DEFAULT 'America/New_York',
    preferred_reminder_time TIME DEFAULT '08:00:00',
    message_tone VARCHAR(20) DEFAULT 'normal',
    created_at TIMESTAMP DEFAULT NOW(),
    last_login_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE INDEX idx_phone_number ON users(phone_number);
CREATE INDEX idx_verification_code ON users(verification_code) WHERE verification_code IS NOT NULL;

CREATE TABLE wins (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    raw_content TEXT NOT NULL,
    polished_content TEXT,
    user_preferred_version VARCHAR(10) DEFAULT 'raw',
    win_category VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_wins_user_id ON wins(user_id);
CREATE INDEX idx_wins_created_at ON wins(created_at DESC);
CREATE INDEX idx_wins_category ON wins(win_category);

CREATE TABLE quotes (
    id SERIAL PRIMARY KEY,
    quote_text TEXT NOT NULL,
    author VARCHAR(100) DEFAULT 'Frank Underwood',
    category VARCHAR(50) DEFAULT 'grit',
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_quotes_category ON quotes(category);

CREATE TABLE milestones (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    milestone_type VARCHAR(50),
    title VARCHAR(200) NOT NULL,
    description TEXT,
    milestone_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_milestones_user_id ON milestones(user_id);
CREATE INDEX idx_milestones_date ON milestones(milestone_date DESC);

CREATE TABLE messages_sent (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    message_text TEXT NOT NULL,
    trigger_type VARCHAR(20) NOT NULL,
    sent_at TIMESTAMP DEFAULT NOW(),
    twilio_sid VARCHAR(100),
    delivery_status VARCHAR(20) DEFAULT 'pending'
);

CREATE INDEX idx_messages_user_id ON messages_sent(user_id);
CREATE INDEX idx_messages_sent_at ON messages_sent(sent_at DESC);
CREATE INDEX idx_messages_trigger ON messages_sent(trigger_type);

CREATE TABLE inbound_messages (
    id SERIAL PRIMARY KEY,
    phone_number VARCHAR(20) NOT NULL,
    message_body TEXT NOT NULL,
    received_at TIMESTAMP DEFAULT NOW(),
    processed BOOLEAN DEFAULT FALSE,
    response_sent BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_inbound_phone ON inbound_messages(phone_number);
CREATE INDEX idx_inbound_processed ON inbound_messages(processed);

CREATE TABLE ai_cleaning_requests (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    win_id INTEGER REFERENCES wins(id) ON DELETE CASCADE,
    original_text TEXT NOT NULL,
    cleaned_text TEXT NOT NULL,
    iteration_number INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_ai_cleaning_user ON ai_cleaning_requests(user_id);
CREATE INDEX idx_ai_cleaning_win ON ai_cleaning_requests(win_id);

CREATE TABLE user_settings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE UNIQUE,
    quote_preference VARCHAR(50) DEFAULT 'frank_underwood',
    enable_milestones BOOLEAN DEFAULT TRUE,
    daily_reminder_enabled BOOLEAN DEFAULT TRUE,
    spiral_button_enabled BOOLEAN DEFAULT TRUE,
    max_daily_messages INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_user_settings_user_id ON user_settings(user_id);

CREATE TABLE rate_limits (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    action_type VARCHAR(50) NOT NULL,
    action_count INTEGER DEFAULT 1,
    window_start TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, action_type)
);

CREATE INDEX idx_rate_limits_user_action ON rate_limits(user_id, action_type);
