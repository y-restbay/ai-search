from __future__ import annotations

from pathlib import Path

from app.config import ENV_FILE, Settings, mask_secret, reload_settings
from app.models import ConfigRequest, ConfigSummary


class ConfigStore:
    def __init__(self, env_file: Path = ENV_FILE):
        self.env_file = env_file

    def summary(self, settings: Settings) -> ConfigSummary:
        return ConfigSummary(
            llm_provider=settings.llm_provider,
            llm_base_url=settings.resolved_llm_base_url,
            llm_model=settings.resolved_llm_model,
            llm_api_key_configured=bool(settings.resolved_llm_api_key),
            llm_api_key_masked=mask_secret(settings.resolved_llm_api_key),
            search_provider=settings.search_provider,
            tavily_api_key_configured=bool(settings.tavily_api_key),
            tavily_api_key_masked=mask_secret(settings.tavily_api_key),
            serpapi_api_key_configured=bool(settings.serpapi_api_key),
            serpapi_api_key_masked=mask_secret(settings.serpapi_api_key),
            brave_api_key_configured=bool(settings.brave_api_key),
            brave_api_key_masked=mask_secret(settings.brave_api_key),
            tavily_max_results=settings.tavily_max_results,
            mock_external_apis=settings.mock_external_apis,
        )

    def save(self, payload: ConfigRequest) -> ConfigSummary:
        current = reload_settings()
        llm_api_key = payload.llm_api_key or current.resolved_llm_api_key
        tavily_api_key = payload.tavily_api_key or current.tavily_api_key
        serpapi_api_key = payload.serpapi_api_key or current.serpapi_api_key
        brave_api_key = payload.brave_api_key or current.brave_api_key
        lines = [
            f"LLM_PROVIDER={payload.llm_provider}",
            f"LLM_API_KEY={llm_api_key}",
            f"LLM_BASE_URL={payload.llm_base_url}",
            f"LLM_MODEL={payload.llm_model}",
            f"DEEPSEEK_API_KEY={llm_api_key}",
            f"DEEPSEEK_BASE_URL={payload.llm_base_url}",
            f"DEEPSEEK_MODEL={payload.llm_model}",
            f"SEARCH_PROVIDER={payload.search_provider}",
            f"TAVILY_API_KEY={tavily_api_key}",
            f"SERPAPI_API_KEY={serpapi_api_key}",
            f"BRAVE_API_KEY={brave_api_key}",
            f"TAVILY_MAX_RESULTS={payload.tavily_max_results}",
            "FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173",
            f"MOCK_EXTERNAL_APIS={'true' if payload.mock_external_apis else 'false'}",
            "",
        ]
        self.env_file.write_text("\n".join(lines), encoding="utf-8")
        self.env_file.chmod(0o600)
        settings = reload_settings()
        return self.summary(settings)
