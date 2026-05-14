import json

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.config import get_settings, reload_settings
from app.models import AnswerRequest, ConfigRequest, ConfigSummary, SearchRequest, SearchResponse
from app.services.answer import AnswerService
from app.services.config_store import ConfigStore
from app.services.search import SearchService


settings = get_settings()
config_store = ConfigStore()

app = FastAPI(title="ai-search", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok", "mock": settings.mock_external_apis}


@app.get("/api/config", response_model=ConfigSummary)
async def get_config() -> ConfigSummary:
    current = reload_settings()
    return config_store.summary(current)


@app.post("/api/config", response_model=ConfigSummary)
async def save_config(payload: ConfigRequest) -> ConfigSummary:
    global settings
    summary = config_store.save(payload)
    settings = get_settings()
    return summary


@app.post("/api/search", response_model=SearchResponse)
async def search(payload: SearchRequest) -> SearchResponse:
    service = SearchService(settings)
    try:
        sources = await service.search(payload.query, payload.max_results)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return SearchResponse(query=payload.query, sources=sources)


@app.post("/api/answer/stream")
async def stream_answer(payload: AnswerRequest) -> StreamingResponse:
    service = AnswerService(settings)

    async def event_stream():
        try:
            async for event in service.stream_answer(payload.query, payload.sources):
                data = json.dumps(event["data"], ensure_ascii=False)
                yield f"event: {event['event']}\ndata: {data}\n\n"
        except Exception as exc:
            data = json.dumps({"message": str(exc)}, ensure_ascii=False)
            yield f"event: error\ndata: {data}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
