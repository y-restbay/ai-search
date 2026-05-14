from __future__ import annotations

from typing import Any

import httpx
from pydantic import SecretStr

from langchain_tavily import TavilySearch
from langchain_tavily._utilities import TavilySearchAPIWrapper

from app.config import Settings
from app.models import Source


MAX_SOURCE_CONTENT_CHARS = 1600


MOCK_RESULTS = [
    {
        "title": "DeepSeek API Docs",
        "url": "https://api-docs.deepseek.com/",
        "content": "DeepSeek offers OpenAI-compatible chat completion APIs with streaming support.",
        "score": 0.98,
    },
    {
        "title": "Tavily Search API",
        "url": "https://docs.tavily.com/",
        "content": "Tavily returns web search results with titles, URLs, content snippets, and scores.",
        "score": 0.94,
    },
    {
        "title": "FastAPI StreamingResponse",
        "url": "https://fastapi.tiangolo.com/advanced/custom-response/",
        "content": "FastAPI can stream responses from generators using StreamingResponse.",
        "score": 0.9,
    },
]


class SearchService:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def search(self, query: str, max_results: int | None = None) -> list[Source]:
        if self.settings.mock_external_apis:
            return self._normalize(MOCK_RESULTS)

        provider = (self.settings.search_provider or "tavily").lower()
        limit = max_results or self.settings.tavily_max_results

        if provider == "tavily":
            if not self.settings.tavily_api_key:
                raise RuntimeError("Tavily API key is not configured.")
            results = await self._search_tavily(query, limit)
            return self._normalize(results)

        if provider == "serpapi":
            if not self.settings.serpapi_api_key:
                raise RuntimeError("SerpApi key is not configured.")
            results = await self._search_serpapi(query, limit)
            return self._normalize(results)

        if provider == "brave":
            if not self.settings.brave_api_key:
                raise RuntimeError("Brave Search API key is not configured.")
            results = await self._search_brave(query, limit)
            return self._normalize(results)

        raise RuntimeError(f"Unsupported search provider: {self.settings.search_provider}")

    async def _search_tavily(self, query: str, limit: int) -> list[dict]:
        api_wrapper = TavilySearchAPIWrapper(
            tavily_api_key=SecretStr(self.settings.tavily_api_key)
        )
        tool = TavilySearch(
            max_results=limit,
            search_depth="advanced",
            include_raw_content=False,
            include_answer=False,
            api_wrapper=api_wrapper,
        )
        response = await tool.ainvoke({"query": query})
        return self._extract_tavily_results(response)

    async def _search_serpapi(self, query: str, limit: int) -> list[dict]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                "https://serpapi.com/search.json",
                params={
                    "engine": "google",
                    "q": query,
                    "num": limit,
                    "api_key": self.settings.serpapi_api_key,
                    "hl": "zh-cn",
                    "gl": "cn",
                },
            )
            response.raise_for_status()
            payload = response.json()

        organic_results = payload.get("organic_results", [])
        return [
            {
                "title": item.get("title"),
                "url": item.get("link"),
                "content": item.get("snippet") or item.get("snippet_highlighted_words", [""])[0],
                "score": None,
            }
            for item in organic_results
        ]

    async def _search_brave(self, query: str, limit: int) -> list[dict]:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                "https://api.search.brave.com/res/v1/web/search",
                params={
                    "q": query,
                    "count": min(limit, 20),
                    "country": "CN",
                    "search_lang": "zh-hans",
                    "ui_lang": "zh-CN",
                    "result_filter": "web",
                },
                headers={
                    "Accept": "application/json",
                    "Accept-Encoding": "gzip",
                    "X-Subscription-Token": self.settings.brave_api_key,
                },
            )
            response.raise_for_status()
            payload = response.json()

        web_results = payload.get("web", {}).get("results", [])
        return [
            {
                "title": item.get("title"),
                "url": item.get("url"),
                "content": item.get("description") or item.get("extra_snippets", [""])[0],
                "score": None,
            }
            for item in web_results
        ]

    def _extract_tavily_results(self, response: object) -> list[dict]:
        if isinstance(response, dict):
            if response.get("error"):
                raise RuntimeError(f"Tavily search failed: {response['error']}")
            raw_results = response.get("results", response.get("data", []))
            return raw_results if isinstance(raw_results, list) else []
        if isinstance(response, list):
            return response
        return []

    def _normalize(self, results: list[dict[str, Any]]) -> list[Source]:
        sources: list[Source] = []
        seen_urls: set[str] = set()
        for result in results:
            url = str(result.get("url") or "").strip()
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)
            sources.append(
                Source(
                    id=len(sources) + 1,
                    title=str(result.get("title") or "Untitled source").strip(),
                    url=url,
                    content=self._trim_content(
                        str(result.get("content") or result.get("raw_content") or "").strip()
                    ),
                    score=result.get("score"),
                )
            )
        return sources

    def _trim_content(self, content: str) -> str:
        if len(content) <= MAX_SOURCE_CONTENT_CHARS:
            return content
        return content[:MAX_SOURCE_CONTENT_CHARS].rstrip() + "..."
