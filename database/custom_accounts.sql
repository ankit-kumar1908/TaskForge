-- TaskForge custom account and password-reset tables.
-- Django migration 0004 also creates these tables and migrates existing auth_user rows.
-- This script is safe to run on a fresh PostgreSQL database before migrate.

CREATE TABLE IF NOT EXISTS tasks_useraccount (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(150) NOT NULL UNIQUE,
    email VARCHAR(254) NOT NULL DEFAULT '',
    password_hash TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    date_joined TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS tasks_useraccount_email_idx
    ON tasks_useraccount (LOWER(email));

CREATE TABLE IF NOT EXISTS tasks_passwordresettoken (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES tasks_useraccount(id) ON DELETE CASCADE,
    token_hash VARCHAR(64) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    used_at TIMESTAMPTZ NULL
);

CREATE INDEX IF NOT EXISTS tasks_reset_user_created_idx
    ON tasks_passwordresettoken (user_id, created_at);
