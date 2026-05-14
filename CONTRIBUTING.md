# Contributing

Thanks for your interest in improving `ai-search`.

This project is intentionally small and hackable: a FastAPI backend, a Vue 3 frontend, and a thin provider layer for models and search APIs. Contributions that keep the project easy to run, easy to understand, and safe to publish are especially welcome.

## Good First Areas

- Improve provider support for OpenAI-compatible models.
- Add more search providers behind the existing search service interface.
- Improve mobile layout and accessibility.
- Add Docker or one-command deployment.
- Improve tests around SSE streaming and configuration persistence.
- Improve documentation and examples.

## Local Development

### Backend

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend
../.venv/bin/python -m uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173/`.

## Configuration

Do not commit real API keys.

Use either:

- The in-app configuration drawer.
- A local `backend/.env` copied from `backend/.env.example`.

Before committing, run:

```bash
python3 scripts/secret_guard.py
```

## Pull Request Guidelines

Please keep PRs focused. A good PR usually does one of these:

- Adds one feature.
- Fixes one bug.
- Improves one area of documentation.
- Refactors one module without changing behavior.

For UI changes, include a screenshot or a short description of what changed visually.

For backend/provider changes, include:

- Provider name or API affected.
- New environment variables, if any.
- How you tested it.

## Code Style

- Follow the existing project structure.
- Keep provider-specific code behind service boundaries.
- Avoid committing generated files unless they are intentionally part of the repo.
- Do not add large dependencies without explaining why.

## Security

Never include secrets in:

- Source files
- Screenshots
- Issues
- Pull requests
- Logs
- README examples

If a secret is accidentally committed, rotate it immediately and remove it from history before making the repository public.

