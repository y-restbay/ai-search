# Security Policy

## Secrets

Never commit API keys, tokens, passwords, private certificates, or populated `.env` files.

This project reads runtime credentials from environment variables:

- `DEEPSEEK_API_KEY`
- `TAVILY_API_KEY`

Use `backend/.env.example` as a template only. Keep the real `backend/.env` file local.

## Before Publishing

Run the local secret guard before committing:

```bash
python3 scripts/secret_guard.py
```

Also enable these GitHub repository protections before pushing public code:

- Secret scanning
- Push protection
- Dependabot alerts
- Code scanning, if available for the repository

If a secret is ever committed or pushed, treat it as compromised: revoke or rotate it with the provider, remove it from the repository history, and verify that GitHub secret scanning no longer reports it.

## Reporting Vulnerabilities

Please report security issues privately through GitHub private vulnerability reporting, or contact the maintainer directly if that feature is not enabled.

