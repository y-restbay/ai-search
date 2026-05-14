# GitHub 发布文案

这份文档是给仓库上线 GitHub 时直接复制使用的。

## Repository Name

`ai-search`

## Short Description / About

Self-hosted AI search engine built with FastAPI, LangChain, Vue 3, and OpenAI-compatible models. Supports Tavily, SerpApi, and Brave Search with streaming cited answers.

## 中文一句话介绍

一个支持联网搜索、流式回答、引用来源和多搜索 API Provider 的 AI 搜索引擎项目。

## GitHub Topics 建议

```text
ai-search
search-engine
rag
fastapi
vue3
langchain
deepseek
openai-compatible
tavily
serpapi
brave-search
sse
llm
ai-tools
research-assistant
```

## 仓库首页推荐文案

### 版本 1：偏产品

`ai-search` is a self-hosted AI search engine for real-time web research. It combines live search APIs with OpenAI-compatible models to generate streaming answers with citations, while still keeping the full result list available.

### 版本 2：偏开发者

An open-source AI search engine starter built with FastAPI, LangChain, and Vue 3. Supports multiple search providers, OpenAI-compatible models, local configuration management, SSE streaming, citations, and expandable result panels.

### 版本 3：偏中文用户

一个面向中文场景的 AI 搜索项目模板：联网搜索 + 大模型综合回答 + 引用来源 + 流式输出 + 本地配置中心，适合二开成研究助手、资讯检索工具或垂直行业搜索产品。

## 发布时可放在 README 顶部的亮点句

```md
Build your own Perplexity-style AI search experience with FastAPI, Vue 3, and OpenAI-compatible models.
```

或：

```md
一个可直接二开的 AI 搜索引擎模板，支持实时网页搜索、流式回答、引用来源和多 Provider 配置。
```

## Release 标题建议

- `v0.1.0 - Initial public release`
- `v0.1.0 - AI search engine MVP`
- `v0.1.0 - First open-source release`

## Release 描述建议

```md
## Highlights

- Real-time AI search workflow with cited answers
- OpenAI-compatible LLM support
- Tavily / SerpApi / Brave Search provider support
- In-app local configuration drawer
- SSE streaming answers
- Expandable full search results panel
- GitHub-ready secret handling and local config storage

## Built With

- FastAPI
- LangChain
- Vue 3
- DeepSeek / OpenAI-compatible APIs
```

## 上线前检查清单

- [ ] README 已更新
- [ ] LICENSE 已添加
- [ ] `python3 scripts/secret_guard.py` 已通过
- [ ] 项目目录内无真实 `.env`
- [ ] GitHub Secret Scanning / Push Protection 已开启
- [ ] About 文案和 topics 已设置
