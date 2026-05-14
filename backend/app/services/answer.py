from __future__ import annotations

import json
from collections.abc import AsyncIterator

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.config import Settings
from app.models import Source


ANSWER_SYSTEM_PROMPT = """你是 ai-search 的研究型 AI 搜索助手。
请基于给定搜索来源回答用户问题，要求：
1. 使用中文回答，结构清晰、信息密度高。
2. 所有来自搜索来源的事实必须用 [编号] 标注引用，例如 [1] 或 [2][4]。
3. 不要编造来源中没有的信息；不确定时明确说明。
4. 可以综合多个来源，但每个关键结论都要有引用。
5. 末尾不要重复列来源清单，前端会单独展示。
"""


RELATED_SYSTEM_PROMPT = """你是搜索引擎的追问推荐器。基于用户问题、搜索来源和最终回答，生成 3-5 个简洁的中文相关问题。
只返回 JSON 数组字符串，不要 Markdown，不要解释。
"""


class AnswerService:
    def __init__(self, settings: Settings):
        self.settings = settings

    def _chat_model(self, *, streaming: bool) -> ChatOpenAI:
        return ChatOpenAI(
            api_key=self.settings.resolved_llm_api_key or "mock-key",
            base_url=self.settings.resolved_llm_base_url,
            model=self.settings.resolved_llm_model,
            temperature=0.2,
            streaming=streaming,
            max_tokens=1800,
        )

    async def stream_answer(self, query: str, sources: list[Source]) -> AsyncIterator[dict]:
        if self.settings.mock_external_apis or not self.settings.resolved_llm_api_key:
            answer = self._mock_answer(query, sources)
            for chunk in self._chunk_text(answer, 18):
                yield {"event": "token", "data": chunk}
            yield {"event": "related", "data": self._mock_related(query)}
            yield {"event": "done", "data": ""}
            return

        prompt = self._build_answer_prompt(query, sources)
        model = self._chat_model(streaming=True)
        full_answer: list[str] = []

        async for chunk in model.astream([SystemMessage(content=ANSWER_SYSTEM_PROMPT), HumanMessage(content=prompt)]):
            text = getattr(chunk, "content", "") or ""
            if text:
                full_answer.append(text)
                yield {"event": "token", "data": text}

        related = await self.generate_related(query, sources, "".join(full_answer))
        yield {"event": "related", "data": related}
        yield {"event": "done", "data": ""}

    async def generate_related(self, query: str, sources: list[Source], answer: str) -> list[str]:
        if self.settings.mock_external_apis or not self.settings.resolved_llm_api_key:
            return self._mock_related(query)

        model = self._chat_model(streaming=False)
        prompt = self._build_related_prompt(query, sources, answer)
        response = await model.ainvoke(
            [SystemMessage(content=RELATED_SYSTEM_PROMPT), HumanMessage(content=prompt)]
        )
        return self._parse_related(str(response.content))

    def _build_answer_prompt(self, query: str, sources: list[Source]) -> str:
        context = "\n\n".join(
            f"[{source.id}] 标题：{source.title}\n链接：{source.url}\n摘要：{source.content}"
            for source in sources
        )
        return f"用户问题：{query}\n\n搜索来源：\n{context or '暂无搜索来源。'}\n\n请生成带引用编号的综合回答。"

    def _build_related_prompt(self, query: str, sources: list[Source], answer: str) -> str:
        compact_sources = "\n".join(f"[{source.id}] {source.title}: {source.content[:240]}" for source in sources[:6])
        return f"用户问题：{query}\n\n回答：{answer[:3000]}\n\n来源摘要：\n{compact_sources}"

    def _parse_related(self, content: str) -> list[str]:
        text = content.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()][:5]
        except json.JSONDecodeError:
            pass
        return [line.strip("- 0123456789.、") for line in content.splitlines() if line.strip()][:5]

    def _mock_answer(self, query: str, sources: list[Source]) -> str:
        citations = "".join(f"[{source.id}]" for source in sources[:2]) or "[1]"
        return (
            f"这是关于“{query}”的本地演示回答。系统会先调用 Tavily 获取最新网页结果，"
            f"再把编号来源注入 DeepSeek V4 的 Prompt 中生成综合结论{citations}。\n\n"
            "在真实环境中，只要配置 `DEEPSEEK_API_KEY` 与 `TAVILY_API_KEY`，这里会变成实时联网搜索与流式模型输出。"
        )

    def _mock_related(self, query: str) -> list[str]:
        return [
            f"{query} 的最新进展是什么？",
            f"{query} 有哪些可靠来源可以继续阅读？",
            f"如何比较不同观点对 {query} 的解释？",
        ]

    def _chunk_text(self, text: str, size: int) -> list[str]:
        return [text[index : index + size] for index in range(0, len(text), size)]
