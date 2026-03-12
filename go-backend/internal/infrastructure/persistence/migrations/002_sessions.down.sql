-- Rollback: drop session_id from messages, drop sessions table
ALTER TABLE messages DROP COLUMN IF EXISTS session_id;
DROP TABLE IF EXISTS sessions;
