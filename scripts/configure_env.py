from __future__ import annotations

from getpass import getpass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / "backend" / ".env"


def prompt_secret(label: str) -> str:
    while True:
        value = getpass(f"{label}: ").strip()
        value = clean_secret(value, label)
        if value:
            return value
        print("Value cannot be empty.")


def clean_secret(value: str, label: str) -> str:
    if ":" in value and label in value:
        value = value.split(":", 1)[1].strip()
    if "=" in value and label in value:
        value = value.split("=", 1)[1].strip()
    return value


def main() -> int:
    print("This writes backend/.env, which is ignored by git.")
    tavily_key = prompt_secret("TAVILY_API_KEY")
    deepseek_key = prompt_secret("DEEPSEEK_API_KEY")

    ENV_PATH.write_text(
        "\n".join(
            [
                f"DEEPSEEK_API_KEY={deepseek_key}",
                "DEEPSEEK_BASE_URL=https://api.deepseek.com",
                "DEEPSEEK_MODEL=deepseek-v4-pro",
                f"TAVILY_API_KEY={tavily_key}",
                "TAVILY_MAX_RESULTS=8",
                "FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173",
                "MOCK_EXTERNAL_APIS=false",
                "",
            ]
        ),
        encoding="utf-8",
    )
    ENV_PATH.chmod(0o600)
    print(f"Wrote {ENV_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
