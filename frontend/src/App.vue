<template>
  <main :class="['app-shell', { 'has-results': hasSearched }]">
    <section class="search-rail">
      <div class="brand-row">
        <div class="mark">a</div>
        <div>
          <p class="eyebrow">ai-search</p>
          <h1>问一个需要联网确认的问题</h1>
        </div>
        <button class="config-button" type="button" title="配置模型和搜索 API" @click="openConfig">
          <Settings2 :size="17" />
        </button>
      </div>

      <form class="search-box" @submit.prevent="runSearch(query)">
        <Search class="search-icon" :size="19" />
        <textarea
          v-model="query"
          rows="1"
          placeholder="搜索最新资讯、技术文档、市场变化..."
          @keydown.enter.exact.prevent="runSearch(query)"
        />
        <button type="submit" :disabled="loading || !query.trim()" title="开始搜索">
          <ArrowUp :size="18" />
        </button>
      </form>

      <div v-if="history.length" class="history">
        <div class="section-label">
          <span>搜索历史</span>
          <button type="button" @click="clearHistory">清空</button>
        </div>
        <button v-for="item in history" :key="item" type="button" @click="runSearch(item)">
          <Clock3 :size="14" />
          <span>{{ item }}</span>
        </button>
      </div>
    </section>

    <section v-if="hasSearched" class="results-pane">
      <header class="results-header">
        <div>
          <p class="eyebrow">Research answer</p>
          <h2>{{ activeQuery }}</h2>
        </div>
        <div class="status-pill">
          <Loader2 v-if="loading" class="spin" :size="15" />
          <CheckCircle2 v-else :size="15" />
          <span>{{ loading ? '联网分析中' : '已完成' }}</span>
        </div>
      </header>

      <div v-if="error" class="error-state">{{ error }}</div>

      <div class="answer-grid">
        <article class="answer-panel">
          <div class="panel-title">
            <Sparkles :size="16" />
            <span>综合回答</span>
          </div>
          <div v-if="!answer && loading" class="skeleton-lines">
            <span></span><span></span><span></span>
          </div>
          <div v-else class="markdown-body" v-html="renderedAnswer"></div>
        </article>

        <aside class="sources-panel">
          <div class="panel-title">
            <BookOpenText :size="16" />
            <span>引用来源</span>
          </div>
          <a
            v-for="source in citedSources"
            :key="source.id"
            class="source-link"
            :href="source.url"
            target="_blank"
            rel="noreferrer"
          >
            <span class="source-index">{{ source.id }}</span>
            <span>{{ source.title }}</span>
            <ExternalLink :size="13" />
          </a>
          <p v-if="!citedSources.length" class="muted">回答中出现引用编号后会在这里收拢。</p>
        </aside>
      </div>

      <section v-if="relatedQuestions.length" class="related-panel">
        <div class="panel-title">
          <MessagesSquare :size="16" />
          <span>继续探索</span>
        </div>
        <button v-for="item in relatedQuestions" :key="item" type="button" @click="runSearch(item)">
          {{ item }}
        </button>
      </section>

      <section :class="['web-results', { 'is-collapsed': !isResultsExpanded }]">
        <button
          class="web-results-toggle"
          type="button"
          :aria-expanded="isResultsExpanded"
          @click="isResultsExpanded = !isResultsExpanded"
        >
          <div class="panel-title">
            <ListFilter :size="16" />
            <span>完整搜索结果</span>
          </div>
          <div class="toggle-meta">
            <span>{{ sources.length }} 条结果</span>
            <ChevronDown :class="['chevron', { open: isResultsExpanded }]" :size="18" />
          </div>
        </button>

        <div v-if="isResultsExpanded" class="results-list">
          <a
            v-for="source in sources"
            :key="source.id"
            class="result-item"
            :href="source.url"
            target="_blank"
            rel="noreferrer"
          >
            <div class="result-meta">
              <span>[{{ source.id }}]</span>
              <span>{{ formatHost(source.url) }}</span>
              <span v-if="source.score">score {{ Number(source.score).toFixed(2) }}</span>
            </div>
            <h3>{{ source.title }}</h3>
            <p>{{ source.content }}</p>
          </a>
        </div>
      </section>
    </section>
  </main>

  <div v-if="isConfigOpen" class="config-overlay" @click.self="isConfigOpen = false">
    <aside class="config-drawer">
      <div class="config-header">
        <div>
          <p class="eyebrow">Local config</p>
          <h3>模型与搜索配置</h3>
        </div>
        <button class="config-close" type="button" @click="isConfigOpen = false">
          <X :size="18" />
        </button>
      </div>

      <div class="config-grid">
        <label class="config-field">
          <span>大模型 Provider</span>
          <select v-model="configForm.llm_provider">
            <option value="deepseek">DeepSeek / OpenAI Compatible</option>
            <option value="openai-compatible">OpenAI Compatible</option>
          </select>
        </label>

        <label class="config-field">
          <span>Base URL</span>
          <input v-model="configForm.llm_base_url" type="text" placeholder="https://api.deepseek.com" />
        </label>

        <label class="config-field">
          <span>模型名</span>
          <input v-model="configForm.llm_model" type="text" placeholder="deepseek-v4-pro" />
        </label>

        <label class="config-field">
          <span>模型 API Key</span>
          <input v-model="configForm.llm_api_key" type="password" placeholder="已保存则留空以保留当前值" />
          <small v-if="configSummary.llm_api_key_configured">当前：{{ configSummary.llm_api_key_masked }}</small>
        </label>

        <label class="config-field">
          <span>搜索 Provider</span>
          <select v-model="configForm.search_provider">
            <option value="tavily">Tavily</option>
            <option value="serpapi">SerpApi (Google)</option>
            <option value="brave">Brave Search</option>
          </select>
        </label>

        <label class="config-field">
          <span>Tavily Key</span>
          <input v-model="configForm.tavily_api_key" type="password" placeholder="Tavily API key" />
          <small v-if="configSummary.tavily_api_key_configured">当前：{{ configSummary.tavily_api_key_masked }}</small>
        </label>

        <label class="config-field">
          <span>SerpApi Key</span>
          <input v-model="configForm.serpapi_api_key" type="password" placeholder="SerpApi key" />
          <small v-if="configSummary.serpapi_api_key_configured">当前：{{ configSummary.serpapi_api_key_masked }}</small>
        </label>

        <label class="config-field">
          <span>Brave Search Key</span>
          <input v-model="configForm.brave_api_key" type="password" placeholder="Brave Search API key" />
          <small v-if="configSummary.brave_api_key_configured">当前：{{ configSummary.brave_api_key_masked }}</small>
        </label>

        <label class="config-field">
          <span>Tavily 结果数</span>
          <input v-model.number="configForm.tavily_max_results" type="number" min="3" max="12" />
        </label>

        <label class="config-check">
          <input v-model="configForm.mock_external_apis" type="checkbox" />
          <span>使用本地 mock 模式</span>
        </label>
      </div>

      <p v-if="configMessage" :class="['config-message', { error: configMessageType === 'error' }]">
        {{ configMessage }}
      </p>

      <div class="config-actions">
        <button type="button" class="secondary-button" @click="isConfigOpen = false">关闭</button>
        <button type="button" class="primary-button" :disabled="configSaving" @click="saveConfig">
          <Loader2 v-if="configSaving" class="spin" :size="15" />
          <span>{{ configSaving ? '保存中' : '保存配置' }}</span>
        </button>
      </div>
    </aside>
  </div>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import {
  ArrowUp,
  BookOpenText,
  ChevronDown,
  CheckCircle2,
  Clock3,
  ExternalLink,
  ListFilter,
  Loader2,
  MessagesSquare,
  Search,
  Settings2,
  Sparkles,
  X
} from 'lucide-vue-next'
import { marked } from 'marked'
import hljs from 'highlight.js'
import { useSearchHistory } from './composables/useSearchHistory'

const { history, addHistory, clearHistory } = useSearchHistory()

const query = ref('')
const activeQuery = ref('')
const answer = ref('')
const sources = ref([])
const relatedQuestions = ref([])
const loading = ref(false)
const error = ref('')
const hasSearched = ref(false)
const isResultsExpanded = ref(false)
const isConfigOpen = ref(false)
const configSaving = ref(false)
const configMessage = ref('')
const configMessageType = ref('info')
const configSummary = reactive({
  llm_api_key_configured: false,
  llm_api_key_masked: '',
  tavily_api_key_configured: false,
  tavily_api_key_masked: '',
  serpapi_api_key_configured: false,
  serpapi_api_key_masked: '',
  brave_api_key_configured: false,
  brave_api_key_masked: ''
})
const configForm = reactive({
  llm_provider: 'deepseek',
  llm_base_url: 'https://api.deepseek.com',
  llm_model: 'deepseek-v4-pro',
  llm_api_key: '',
  search_provider: 'tavily',
  tavily_api_key: '',
  serpapi_api_key: '',
  brave_api_key: '',
  tavily_max_results: 8,
  mock_external_apis: false
})

marked.use({
  async: false,
  breaks: true,
  gfm: true,
  highlight(code, lang) {
    const language = hljs.getLanguage(lang) ? lang : 'plaintext'
    return hljs.highlight(code, { language }).value
  }
})

const renderedAnswer = computed(() => {
  if (!answer.value) return ''
  return marked.parse(linkCitations(answer.value))
})

const citedSources = computed(() => {
  const ids = new Set()
  for (const match of answer.value.matchAll(/\[(\d+)\]/g)) ids.add(Number(match[1]))
  return sources.value.filter((source) => ids.has(source.id))
})

async function runSearch(rawQuery) {
  const nextQuery = rawQuery.trim()
  if (!nextQuery || loading.value) return

  query.value = nextQuery
  activeQuery.value = nextQuery
  hasSearched.value = true
  loading.value = true
  answer.value = ''
  sources.value = []
  relatedQuestions.value = []
  isResultsExpanded.value = false
  error.value = ''
  addHistory(nextQuery)

  try {
    const searchResponse = await fetch('/api/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: nextQuery, max_results: 8 })
    })
    if (!searchResponse.ok) throw new Error(await searchResponse.text())
    const searchData = await searchResponse.json()
    sources.value = searchData.sources || []
    await streamAnswer(nextQuery, sources.value)
  } catch (err) {
    error.value = normalizeError(err)
  } finally {
    loading.value = false
  }
}

async function streamAnswer(nextQuery, nextSources) {
  const response = await fetch('/api/answer/stream', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query: nextQuery, sources: nextSources })
  })
  if (!response.ok || !response.body) throw new Error(await response.text())

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { value, done } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    const events = buffer.split('\n\n')
    buffer = events.pop() || ''
    events.forEach(handleSseEvent)
  }
}

function handleSseEvent(rawEvent) {
  const lines = rawEvent.split('\n')
  const event = lines.find((line) => line.startsWith('event:'))?.slice(6).trim() || 'message'
  const dataLine = lines.find((line) => line.startsWith('data:'))
  const parsed = dataLine ? JSON.parse(dataLine.slice(5).trim()) : ''

  if (event === 'token') answer.value += parsed
  if (event === 'related') relatedQuestions.value = Array.isArray(parsed) ? parsed : []
  if (event === 'error') error.value = parsed?.message || '生成回答失败'
}

function linkCitations(markdown) {
  return markdown.replace(/\[(\d+)\]/g, (_, id) => {
    const source = sources.value.find((item) => item.id === Number(id))
    if (!source) return `[${id}]`
    return `<a class="citation" href="${source.url}" target="_blank" rel="noreferrer">[${id}]</a>`
  })
}

function formatHost(url) {
  try {
    return new URL(url).hostname.replace(/^www\./, '')
  } catch {
    return url
  }
}

function normalizeError(err) {
  const message = err instanceof Error ? err.message : String(err)
  return message || '请求失败，请检查后端服务和环境变量。'
}

async function openConfig() {
  configMessage.value = ''
  isConfigOpen.value = true
  await loadConfig()
}

async function loadConfig() {
  const response = await fetch('/api/config')
  const data = await response.json()
  Object.assign(configSummary, data)
  configForm.llm_provider = data.llm_provider
  configForm.llm_base_url = data.llm_base_url
  configForm.llm_model = data.llm_model
  configForm.search_provider = data.search_provider
  configForm.tavily_max_results = data.tavily_max_results
  configForm.mock_external_apis = data.mock_external_apis
  configForm.llm_api_key = ''
  configForm.tavily_api_key = ''
  configForm.serpapi_api_key = ''
  configForm.brave_api_key = ''
}

async function saveConfig() {
  configSaving.value = true
  configMessage.value = ''
  try {
    const payload = {
      ...configForm,
      llm_api_key: configForm.llm_api_key || undefined,
      tavily_api_key: configForm.tavily_api_key || undefined,
      serpapi_api_key: configForm.serpapi_api_key || undefined,
      brave_api_key: configForm.brave_api_key || undefined
    }
    const response = await fetch('/api/config', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
    if (!response.ok) throw new Error(await response.text())
    const data = await response.json()
    Object.assign(configSummary, data)
    configForm.llm_api_key = ''
    configForm.tavily_api_key = ''
    configForm.serpapi_api_key = ''
    configForm.brave_api_key = ''
    configMessageType.value = 'info'
    configMessage.value = '配置已保存到本地 backend/.env。'
  } catch (err) {
    configMessageType.value = 'error'
    configMessage.value = normalizeError(err)
  } finally {
    configSaving.value = false
  }
}
</script>
