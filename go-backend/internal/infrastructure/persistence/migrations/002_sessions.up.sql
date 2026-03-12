-- Sessions: 会话属于项目，一个项目下可有多个会话
CREATE TABLE IF NOT EXISTS sessions (
    id           VARCHAR(36) PRIMARY KEY,
    project_id    VARCHAR(36) NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    title         VARCHAR(255) NOT NULL DEFAULT '新对话',
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_sessions_project_id ON sessions (project_id);
CREATE INDEX IF NOT EXISTS idx_sessions_updated_at ON sessions (updated_at DESC);

-- 消息归属到会话（先加可空列）
ALTER TABLE messages ADD COLUMN IF NOT EXISTS session_id VARCHAR(36) REFERENCES sessions(id) ON DELETE CASCADE;
CREATE INDEX IF NOT EXISTS idx_messages_session_id_created_at ON messages (session_id, created_at);

-- 为每个已有项目创建默认会话
INSERT INTO sessions (id, project_id, title, created_at, updated_at)
SELECT 
    gen_random_uuid()::text,
    p.id,
    '默认对话',
    p.created_at,
    p.updated_at
FROM projects p
WHERE NOT EXISTS (SELECT 1 FROM sessions s WHERE s.project_id = p.id);

-- 把现有消息绑定到对应项目的默认会话（每个项目仅有一条默认会话）
UPDATE messages m
SET session_id = (SELECT s.id FROM sessions s WHERE s.project_id = m.project_id ORDER BY s.created_at ASC LIMIT 1)
WHERE m.session_id IS NULL;

-- 将会话设为必填
ALTER TABLE messages ALTER COLUMN session_id SET NOT NULL;
