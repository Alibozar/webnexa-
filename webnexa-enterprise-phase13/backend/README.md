# WEBNEXA API — local development

Start PostgreSQL from the repository root with `docker compose up -d db`.

Then run:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs

Health: http://localhost:8000/health

`POST /api/v1/leads` accepts `name`, `contact` (email or phone), `message`, `language` (`UZ`, `RU`, `EN`) and optional honeypot field `website`.

## Production hardening still required
- Replace startup `create_all` with reviewed Alembic migrations.
- Use managed PostgreSQL and deployment secrets.
- Replace in-memory throttling with Redis or Cloudflare edge/WAF rules.
- Add Turnstile, monitoring, backup/restore drills and retention policy.
- Add authenticated CRM delivery and admin authorization before exposing lead records.
- Configure exact production CORS origins and HTTPS.
