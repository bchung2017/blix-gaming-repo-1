CREATE TABLE IF NOT EXISTS messages (
  id         TEXT PRIMARY KEY,
  created_at BIGINT NOT NULL,
  name       TEXT   NOT NULL,
  email      TEXT   NOT NULL,
  body       TEXT   NOT NULL
);
