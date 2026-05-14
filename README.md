# ai-search

一个面向中文场景的 AI 搜索引擎项目：用户输入自然语言问题，系统先调用联网搜索获取最新网页信息，再将搜索结果交给大模型综合分析，输出一份带引用来源的智能回答，同时保留完整搜索结果列表，适合做研究、资讯检索、技术问答和资料汇总。

> 当前版本基于 `FastAPI + LangChain + Vue 3`，默认支持 `DeepSeek / OpenAI-compatible` 大模型，以及 `Tavily / SerpApi (Google) / Brave Search` 三种主流搜索 API。

## 项目预览

- AI 综合回答：流式输出，支持引用编号跳转
- 完整搜索结果：默认折叠，点击后展开
- 本地配置中心：可在页面内配置模型和搜索 API
- 搜索历史与相关问题：方便继续探索同一主题

如果你正在寻找一个可以直接二开、部署、或者继续包装成产品原型的 AI 搜索项目，这个仓库就是为这件事准备的。

## 核心特性

### 1. AI 联网搜索
- 使用搜索 API 获取实时网页结果
- 将搜索结果注入 Prompt，交给大模型做综合推理
- 输出更像研究助手，而不只是“搜索结果拼接器”

### 2. 带引用的回答
- 回答中的关键信息自动附带 `[1] [2]` 这种来源编号
- 右侧引用栏集中展示当前回答实际引用到的网页
- 保留传统搜索体验，避免“只给结论不给出处”

### 3. 完整搜索结果保留
- 底部保留完整搜索结果列表
- 即使 AI 没有引用到，也能手动点开原始结果继续查看
- 默认折叠，避免页面过长

### 4. 流式输出体验
- 采用 SSE 推送模型回答
- 前端呈现打字机式流式生成体验
- 比“等整段返回”更接近真实 AI 搜索产品

### 5. 页面内本地配置
- 内置 `配置` 按钮
- 可直接在页面中配置：
  - 大模型 Provider
  - Base URL
  - 模型名
  - 搜索 Provider
  - 各搜索 API Key
- 配置写入本地 `backend/.env`，不会提交到 Git

### 6. 开箱即用的开源安全策略
- 内置 `.gitignore`
- 内置 `secret_guard.py`
- 内置 `SECURITY.md`
- 适合后续公开到 GitHub

## 支持的 Provider

### 大模型
- `DeepSeek`
- 任意 `OpenAI-compatible` 接口

你可以使用：
- `DeepSeek`
- 自建 OpenAI 兼容代理
- 任何支持 OpenAI Chat Completions 兼容协议的推理服务

### 搜索 API
- `Tavily`
- `SerpApi (Google Search)`
- `Brave Search API`

这三个 provider 已经在后端中做成统一抽象，前端通过配置面板切换即可。

## 技术栈

### 后端
- `Python`
- `FastAPI`
- `LangChain`
- `httpx`

### 前端
- `Vue 3`
- `Vite`
- `marked`
- `highlight.js`
- `lucide-vue-next`

### AI / Search
- `DeepSeek V4 / OpenAI-compatible chat model`
- `Tavily Search`
- `SerpApi`
- `Brave Search`

## 项目结构

```text
ai-search/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── models.py
│   │   └── services/
│   │       ├── answer.py
│   │       ├── search.py
│   │       └── config_store.py
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.vue
│   │   ├── main.js
│   │   ├── composables/
│   │   └── styles/
│   ├── public/
│   ├── package.json
│   └── vite.config.js
├── scripts/
│   ├── configure_env.py
│   └── secret_guard.py
├── SECURITY.md
└── README.md
```

## 快速开始

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd ai-search
```

### 2. 启动后端

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend
../.venv/bin/python -m uvicorn app.main:app --reload --port 8000
```

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

打开：

- 前端：http://127.0.0.1:5173/
- 后端：http://127.0.0.1:8000/

## 配置方式

你有两种方式配置模型和搜索 API。

### 方式一：通过页面内配置按钮

这是最推荐的方式。

启动项目后，点击页面左上区域的 `配置` 按钮，可以直接填写：

- 大模型 Provider
- Base URL
- 模型名
- 模型 API Key
- 搜索 Provider
- Tavily / SerpApi / Brave 对应 API Key

保存后会写入本地 `backend/.env`。

### 方式二：手动创建本地环境文件

复制模板：

```bash
cp backend/.env.example backend/.env
```

然后填写：

```env
LLM_PROVIDER=deepseek
LLM_API_KEY=your_model_key
LLM_BASE_URL=https://api.deepseek.com
LLM_MODEL=deepseek-v4-pro

SEARCH_PROVIDER=tavily
TAVILY_API_KEY=your_tavily_key

SERPAPI_API_KEY=
BRAVE_API_KEY=

TAVILY_MAX_RESULTS=8
FRONTEND_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
MOCK_EXTERNAL_APIS=false
```

## Mock 模式

如果你暂时不想配置真实 API，可以使用 mock 模式：

```env
MOCK_EXTERNAL_APIS=true
```

这样仍然可以演示和开发整套前后端体验，包括：
- 搜索流程
- 流式回答
- 引用渲染
- 搜索历史
- 相关问题推荐

## API 说明

### `GET /api/health`
返回服务健康状态。

### `GET /api/config`
读取当前本地配置摘要（只返回是否已配置和掩码，不返回明文密钥）。

### `POST /api/config`
保存本地配置到 `backend/.env`。

### `POST /api/search`
执行联网搜索，返回标准化后的搜索结果列表。

### `POST /api/answer/stream`
根据搜索结果生成 AI 回答，并通过 SSE 持续推送：
- `token`
- `related`
- `done`
- `error`

## 界面设计说明

这个项目的前端方向不是“营销页”，而是偏研究工具的高密度界面：

- 首页：居中大搜索框，降低第一次使用门槛
- 结果页：宽屏布局，回答区尽量放大
- 引用区：单独列出实际使用到的来源
- 搜索结果：默认折叠，展开后双列显示，减少页面噪音

整体风格参考了 `Perplexity / Claude / research workspace` 这类工具化体验，而不是纯资讯门户。

## 适合怎么用

你可以基于这个项目继续做：

- AI 搜索产品原型
- 公司内部知识检索前端
- 研究助手 / 学术资料辅助工具
- 新闻聚合分析工具
- 面向垂直行业的检索问答系统

## 为什么这个项目适合开源

因为它有几个很适合被他人 fork 和二开的特点：

1. 技术栈清晰：前后端分离，容易读懂
2. 架构简单：搜索、回答、配置三层职责明确
3. 配置灵活：模型和搜索 provider 都可替换
4. 安全基线已做好：适合公开仓库
5. 产品感足够强：不是“只跑通接口”的 demo

## 开源前安全步骤

上传 GitHub 前，建议严格做这几步：

### 1. 检查本地 secret

```bash
python3 scripts/secret_guard.py
```

### 2. 确保不要提交真实环境文件

项目默认已经忽略：

- `backend/.env`
- `frontend/.env`
- 其他本地敏感文件

### 3. 开启 GitHub 安全能力

建议在仓库设置里开启：

- Secret scanning
- Push protection
- Dependabot alerts
- Code scanning

### 4. 如果曾经泄露过 key，立即轮换

只要密钥出现过聊天记录、日志、历史提交或截图，就建议视为可能泄露并尽快 rotate。

## Roadmap

后续很适合继续扩展的方向：

- [ ] 多轮对话搜索上下文
- [ ] 用户可切换不同回答风格（简洁 / 深度 / 学术）
- [ ] 登录与云端搜索历史
- [ ] 自定义 Prompt 模板
- [ ] 来源可信度排序
- [ ] 搜索结果过滤（网页 / 新闻 / 学术 / 社区）
- [ ] Docker 一键部署
- [ ] 暗色模式
- [ ] 移动端更深度优化

## 常见问题

### 1. 为什么搜索结果为空？

先检查：
- 搜索 provider 是否正确
- 对应 API key 是否已配置
- 是否意外开启了 `mock` 模式

### 2. 为什么 AI 回答没有内容？

通常是：
- 大模型 key / base URL / 模型名配置错误
- 上游模型接口暂时不可用
- 搜索结果为空导致上下文不足

### 3. 配置会不会被提交到 Git？

不会。页面内保存的配置写入本地 `backend/.env`，该文件默认被 `.gitignore` 忽略。

## 许可证

本项目使用 [MIT License](./LICENSE)。

## 致谢

感谢这些工具和服务让项目可以快速落地：

- FastAPI
- Vue 3
- LangChain
- DeepSeek
- Tavily
- SerpApi
- Brave Search

---

如果你准备把这个仓库发到 GitHub，建议同时配合使用 [`docs/GITHUB_COPY.md`](/Users/abc/my_project/ai-search/docs/GITHUB_COPY.md) 里的仓库简介、About 文案和 topics 建议，一次性把门面也收拾漂亮。
