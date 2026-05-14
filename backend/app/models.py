from __future__ import annotations

from typing import Optional, Union

from pydantic import BaseModel, Field, HttpUrl


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    max_results: Optional[int] = Field(default=None, ge=3, le=12)


class Source(BaseModel):
    id: int
    title: str
    url: Union[HttpUrl, str]
    content: str
    score: Optional[float] = None


class SearchResponse(BaseModel):
    query: str
    sources: list[Source]


class AnswerRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    sources: list[Source] = Field(default_factory=list)


class ConfigRequest(BaseModel):
    llm_provider: str = Field(default="deepseek", min_length=1, max_length=50)
    llm_base_url: str = Field(default="https://api.deepseek.com", min_length=1, max_length=300)
    llm_model: str = Field(default="deepseek-v4-pro", min_length=1, max_length=100)
    llm_api_key: str = Field(default="", max_length=300)
    search_provider: str = Field(default="tavily", min_length=1, max_length=50)
    tavily_api_key: str = Field(default="", max_length=300)
    serpapi_api_key: str = Field(default="", max_length=300)
    brave_api_key: str = Field(default="", max_length=300)
    tavily_max_results: int = Field(default=8, ge=3, le=12)
    mock_external_apis: bool = False


class ConfigSummary(BaseModel):
    llm_provider: str
    llm_base_url: str
    llm_model: str
    llm_api_key_configured: bool
    llm_api_key_masked: str
    search_provider: str
    tavily_api_key_configured: bool
    tavily_api_key_masked: str
    serpapi_api_key_configured: bool
    serpapi_api_key_masked: str
    brave_api_key_configured: bool
    brave_api_key_masked: str
    tavily_max_results: int
    mock_external_apis: bool
