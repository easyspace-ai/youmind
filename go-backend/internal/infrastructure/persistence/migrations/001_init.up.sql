-- YouMind initial schema (v2)

CREATE TABLE IF NOT EXISTS users (
    id              VARCHAR(36) PRIMARY KEY,
    username        VARCHAR(50)  NOT NULL UNIQUE,
    email           VARCHAR(100) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    subscription_plan VARCHAR(20) NOT NULL DEFAULT 'free',
    credits_balance   INTEGER     NOT NULL DEFAULT 1000,
    credits_used      INTEGER     NOT NULL DEFAULT 0,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_users_username ON users (username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users (email);

CREATE TABLE IF NOT EXISTS projects (
    id           VARCHAR(36) PRIMARY KEY,
    user_id      VARCHAR(36) REFERENCES users(id) ON DELETE SET NULL,
    name         VARCHAR(255) NOT NULL,
    description  TEXT,
    cover_image  VARCHAR(500),
    status       VARCHAR(20)  NOT NULL DEFAULT 'active',
    created_at   TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_projects_user_id ON projects (user_id);
CREATE INDEX IF NOT EXISTS idx_projects_status ON projects (status);
CREATE INDEX IF NOT EXISTS idx_projects_updated_at ON projects (updated_at DESC);

CREATE TABLE IF NOT EXISTS messages (
    id          VARCHAR(36) PRIMARY KEY,
    project_id  VARCHAR(36) NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    role        VARCHAR(20) NOT NULL,
    content     TEXT        NOT NULL,
    skill_id    VARCHAR(36),
    attachments JSONB,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_messages_project_id_created_at ON messages (project_id, created_at);

CREATE TABLE IF NOT EXISTS resources (
    id          VARCHAR(36) PRIMARY KEY,
    project_id  VARCHAR(36) NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    type        VARCHAR(20) NOT NULL,
    name        VARCHAR(255) NOT NULL,
    content     TEXT,
    url         VARCHAR(500),
    size        VARCHAR(50),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_resources_project_id ON resources (project_id);
CREATE INDEX IF NOT EXISTS idx_resources_type ON resources (type);

CREATE TABLE IF NOT EXISTS skills (
    id            VARCHAR(36) PRIMARY KEY,
    name          VARCHAR(255) NOT NULL,
    description   TEXT,
    icon          VARCHAR(50),
    category      VARCHAR(50) NOT NULL DEFAULT 'other',
    author        VARCHAR(100),
    users_count   INTEGER      NOT NULL DEFAULT 0,
    rating        DOUBLE PRECISION NOT NULL DEFAULT 0,
    tags          JSONB,
    system_prompt TEXT,
    is_installed  BOOLEAN NOT NULL DEFAULT FALSE,
    is_personal   BOOLEAN NOT NULL DEFAULT FALSE,
    is_recommended BOOLEAN NOT NULL DEFAULT FALSE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_skills_category ON skills (category);
CREATE INDEX IF NOT EXISTS idx_skills_is_installed ON skills (is_installed);
CREATE INDEX IF NOT EXISTS idx_skills_is_recommended ON skills (is_recommended);

CREATE TABLE IF NOT EXISTS transactions (
    id               VARCHAR(36) PRIMARY KEY,
    user_id          VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    amount           INTEGER     NOT NULL,
    reason           VARCHAR(255) NOT NULL,
    prompt_tokens    INTEGER,
    completion_tokens INTEGER,
    model_id         VARCHAR(100),
    project_id       VARCHAR(36),
    message_id       VARCHAR(36),
    created_at       TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_transactions_user_id_created_at ON transactions (user_id, created_at DESC);
