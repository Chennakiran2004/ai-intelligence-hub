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
  image_url: string
  summary: string
  key_takeaway: string
  verification_status: string
  fact_check: Array<{ claim: string; status: string; explanation: string; sources: string[] }>
  source_credibility: { category?: string; domain?: string; explanation?: string }
  published_at: string | null
  created_at: string
  saved: boolean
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

export interface AnswerImage {
  url: string
  description?: string
}

export interface ReportSummary {
  id: number
  topic: string
  title: string
  summary: string
  images: AnswerImage[]
  mode: 'quick' | 'deep'
  created_at: string
}

export interface ResearchReport extends ReportSummary {
  key_findings: string[]
  sources: Array<{ title?: string; url: string }>
  full_report: string
  fact_check: NewsArticle['fact_check']
  status: string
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

export interface SearchResult {
  id: string
  kind: 'news' | 'research'
  record_id: number
  title: string
  snippet: string
  image_url: string
  url: string
  topic: string
}
