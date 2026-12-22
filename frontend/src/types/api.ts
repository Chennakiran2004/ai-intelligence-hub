export interface User {
  id: number
  username: string
  email: string
  date_joined: string
}

export interface Tokens {
  access: string
  refresh: string
}

export interface Preference {
  id: number
  topics: string[]
  daily_digest_enabled: boolean
  created_at: string
  updated_at: string
}

export interface NewsArticle {
  id: number
  title: string
  url: string
  topic: string
  content: string
  summary: string
  key_takeaway: string
  relevance_score: number
  relevance_reason: string
  verification_status: string
  fact_check: Array<{ claim: string; status: string; explanation: string; sources: string[] }>
  source_credibility: { category?: string; domain?: string; explanation?: string }
  published_at: string | null
  created_at: string
}

export interface Paginated<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface DailyDigest {
  id: number
  digest_date: string
  topics: string[]
  content: string
  created_at: string
}

export interface ResearchReport {
  id: number
  topic: string
  title: string
  summary: string
  key_findings: string[]
  sources: Array<{ title?: string; url: string; content?: string }>
  full_report: string
  status: string
  created_at: string
}

export interface GenerationJob {
  id: string
  job_type: 'news' | 'research'
  status: 'queued' | 'running' | 'completed' | 'failed'
  created_at: string
  started_at: string | null
  completed_at: string | null
  error_message: string
  result_id: string
  result_url: string | null
}

export interface Notification {
  id: number
  kind: string
  title: string
  message: string
  link: string
  read_at: string | null
  created_at: string
}

export interface SemanticResult {
  id: string
  text: string
  metadata: { kind?: string; record_id?: string; topic?: string; url?: string }
  distance: number
}
