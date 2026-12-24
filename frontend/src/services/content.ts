import { http } from './http'
import type { DailyDigest, NewsArticle, Paginated, Preference, ReportSummary, ResearchReport, SearchResult } from '../types/api'

type Queued = { job_id: string; status: string; message: string }

export const contentService = {
  async topics() {
    const { data } = await http.get<{ topics: string[] }>('/preferences/topics/')
    return data.topics
  },
  async preferences() {
    const { data } = await http.get<Preference>('/preferences/')
    return data
  },
  async updatePreferences(value: Partial<Pick<Preference, 'topics' | 'daily_digest_enabled'>>) {
    const { data } = await http.patch<Preference>('/preferences/', value)
    return data
  },
  async news(params: { page_size?: number; topic?: string; saved?: boolean } = {}) {
    const { data } = await http.get<Paginated<NewsArticle>>('/news/', { params })
    return data.results
  },
  async setSaved(id: number, saved: boolean) {
    await (saved ? http.post(`/news/${id}/save/`) : http.delete(`/news/${id}/save/`))
  },
  async digests() {
    const { data } = await http.get<DailyDigest[]>('/news/digest/')
    return data
  },
  async generateNews() {
    const { data } = await http.post<Queued>('/news/generate/')
    return data
  },
  async reports() {
    const { data } = await http.get<ReportSummary[]>('/research/')
    return data
  },
  async report(id: string | number) {
    const { data } = await http.get<ResearchReport>(`/research/${id}/`)
    return data
  },
  async quickAnswer(topic: string) {
    const { data } = await http.post<ResearchReport>('/research/quick/', { topic }, { timeout: 120_000 })
    return data
  },
  async generateResearch(topic: string) {
    const { data } = await http.post<Queued>('/research/generate/', { topic })
    return data
  },
  async search(query: string) {
    const { data } = await http.get<{ results: SearchResult[] }>('/search/semantic/', { params: { q: query, limit: 12 } })
    return data.results
  },
}
