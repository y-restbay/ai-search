import { ref } from 'vue'

const STORAGE_KEY = 'ai-search-history'

export function useSearchHistory() {
  const history = ref(loadHistory())

  function addHistory(query) {
    const normalized = query.trim()
    if (!normalized) return
    history.value = [normalized, ...history.value.filter((item) => item !== normalized)].slice(0, 12)
    localStorage.setItem(STORAGE_KEY, JSON.stringify(history.value))
  }

  function clearHistory() {
    history.value = []
    localStorage.removeItem(STORAGE_KEY)
  }

  return { history, addHistory, clearHistory }
}

function loadHistory() {
  try {
    const parsed = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]')
    return Array.isArray(parsed) ? parsed.filter(Boolean).slice(0, 12) : []
  } catch {
    return []
  }
}

