import { http } from './http'
import type { GenerationJob, Paginated } from '../types/api'

export const jobsService = {
  async list() {
    const { data } = await http.get<Paginated<GenerationJob> | GenerationJob[]>('/jobs/')
    return Array.isArray(data) ? data : data.results
  },
  async get(id: string) {
    const { data } = await http.get<GenerationJob>(`/jobs/${id}/`)
    return data
  },
}
