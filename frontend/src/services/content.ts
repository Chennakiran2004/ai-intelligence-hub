import { http } from './http'
import type { DailyDigest, NewsArticle, Paginated, Preference, ResearchReport } from '../types/api'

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
  async news(params: { page?: number; page_size?: number; topic?: string; search?: string } = {}) {
    const { data } = await http.get<Paginated<NewsArticle>>('/news/', { params })
    return data
  },
  async digests() {
    const { data } = await http.get<Paginated<DailyDigest> | DailyDigest[]>('/news/digest/')
    return Array.isArray(data) ? data : data.results
  },
  async generateNews() {
    const { data } = await http.post<{ job_id: string; status: string; message: string }>('/news/generate/')
    return data
  },
  async researchReports() {
    const { data } = await http.get<Paginated<ResearchReport> | ResearchReport[]>('/research/')
    return Array.isArray(data) ? data : data.results
  },
  async generateResearch(topic: string) {
    const { data } = await http.post<{ job_id: string; status: string; message: string }>('/research/generate/', { topic })
    return data
  },
}
