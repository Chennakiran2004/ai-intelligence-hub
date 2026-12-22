import { http } from './http'
import type { SemanticResult } from '../types/api'

export const searchService = {
  async semantic(query: string, limit = 10) {
    const { data } = await http.get<{ results: SemanticResult[] }>('/search/semantic/', { params: { q: query, limit } })
    return data.results
  },
}
