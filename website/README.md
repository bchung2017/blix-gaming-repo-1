# BLiX Gaming website

Flask site: home page, `/play/dragon-drift/`, `/privacy`, `/data-policy`, contact form, `/healthz`.

Storage follows the stackify pattern: SQLite by default; set `DATABASE_URL`
(Supabase **Session pooler**, port 5432) and contact messages go to Postgres,
isolated in schema `DB_SCHEMA` (`blix_site` in `render.yaml`).

```bash
pip install -r requirements.txt
flask --app wsgi run --debug        # http://127.0.0.1:5000
flask --app wsgi messages           # dump contact-form messages as JSON lines
```

## Updating the web game

Render only sees `website/` (`rootDir`), so the site carries a copy of the game.
After changing `www/`, run from the repo root and commit the result:

```bash
cp www/index.html www/native-bridge.js website/app/games/dragon-drift/
```

## Deploy (Render)

`render.yaml` at the repo root is a Blueprint. Render dashboard → New →
Blueprint → pick this repo/branch. It prompts for `DATABASE_URL`: leave it
empty for SQLite (wiped on every deploy/restart on the free plan) or paste a
Session pooler URI to keep messages.

Moving existing SQLite messages into Postgres once:

```bash
DATABASE_URL=... DB_SCHEMA=blix_site python scripts/migrate_sqlite_to_pg.py site.db
```

Before publishing: replace `CONTACT_EMAIL` (placeholder `hello@blixgaming.com`)
with an inbox you actually read; it appears in both policies.
