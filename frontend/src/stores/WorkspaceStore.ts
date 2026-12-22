import { makeAutoObservable, runInAction } from 'mobx'
import { contentService } from '../services/content'
import { jobsService } from '../services/jobs'
import { notificationsService } from '../services/notifications'
import { searchService } from '../services/search'
import { errorMessage } from '../services/http'
import type { DailyDigest, GenerationJob, NewsArticle, Notification, Preference, ResearchReport, SemanticResult } from '../types/api'

export class WorkspaceStore {
  topics: string[] = []
  preference: Preference | null = null
  articles: NewsArticle[] = []
  digests: DailyDigest[] = []
  reports: ResearchReport[] = []
  jobs: GenerationJob[] = []
  notifications: Notification[] = []
  searchResults: SemanticResult[] = []
  searchQuery = ''
  newsSearch = ''
  selectedTopic = ''
  busy = new Set<string>()
  error = ''
  notice = ''
  pollTimers = new Map<string, ReturnType<typeof setTimeout>>()
  pollingJobs = new Set<string>()
  pollAttempts = new Map<string, number>()

  constructor() { makeAutoObservable(this, {}, { autoBind: true }) }

  get unreadCount() { return this.notifications.filter((item) => !item.read_at).length }
  get latestDigest() { return this.digests[0] }

  async loadWorkspace() {
    await Promise.allSettled([this.loadTopicsAndPreferences(), this.loadNews(), this.loadDigests(), this.loadReports(), this.loadJobs(), this.loadNotifications()])
  }

  setBusy(key: string, value: boolean) { value ? this.busy.add(key) : this.busy.delete(key) }
  async loadTopicsAndPreferences() {
    this.setBusy('preferences', true)
    try {
      const [topics, preference] = await Promise.all([contentService.topics(), contentService.preferences()])
      runInAction(() => { this.topics = topics; this.preference = preference })
    } catch (error) { runInAction(() => { this.error = errorMessage(error) }) }
    finally { runInAction(() => this.setBusy('preferences', false)) }
  }
  async loadNews() {
    this.setBusy('news', true)
    try {
      const page = await contentService.news({ page_size: 50, topic: this.selectedTopic || undefined, search: this.newsSearch || undefined })
      runInAction(() => { this.articles = page.results })
    } catch (error) { runInAction(() => { this.error = errorMessage(error) }) }
    finally { runInAction(() => this.setBusy('news', false)) }
  }
  async loadDigests() { try { const data = await contentService.digests(); runInAction(() => { this.digests = data }) } catch (error) { runInAction(() => { this.error = errorMessage(error) }) } }
  async loadReports() { try { const data = await contentService.researchReports(); runInAction(() => { this.reports = data }) } catch (error) { runInAction(() => { this.error = errorMessage(error) }) } }
  async loadJobs() { try { const data = await jobsService.list(); runInAction(() => { this.jobs = data }); this.watchJobs() } catch (error) { runInAction(() => { this.error = errorMessage(error) }) } }
  async loadNotifications() { try { const data = await notificationsService.list(); runInAction(() => { this.notifications = data }) } catch (error) { runInAction(() => { this.error = errorMessage(error) }) } }

  async savePreferences(topics: string[], digestEnabled: boolean) {
    this.setBusy('preferences', true); this.error = ''; this.notice = ''
    try {
      const preference = await contentService.updatePreferences({ topics, daily_digest_enabled: digestEnabled })
      runInAction(() => { this.preference = preference; this.notice = 'Your preferences are saved.' })
      await this.loadNews()
    } catch (error) { runInAction(() => { this.error = errorMessage(error) }) }
    finally { runInAction(() => this.setBusy('preferences', false)) }
  }

  async generateNews() {
    this.setBusy('generate-news', true); this.error = ''; this.notice = ''
    try {
      const queued = await contentService.generateNews()
      runInAction(() => { this.notice = 'Your personalized digest is queued.' })
      await this.loadJobs()
      this.pollJob(queued.job_id)
    } catch (error) { runInAction(() => { this.error = errorMessage(error) }) }
    finally { runInAction(() => this.setBusy('generate-news', false)) }
  }

  async generateResearch(topic: string) {
    this.setBusy('generate-research', true); this.error = ''; this.notice = ''
    try {
      const queued = await contentService.generateResearch(topic)
      runInAction(() => { this.notice = `Research on “${topic}” is queued.` })
      await this.loadJobs()
      this.pollJob(queued.job_id)
    } catch (error) { runInAction(() => { this.error = errorMessage(error) }) }
    finally { runInAction(() => this.setBusy('generate-research', false)) }
  }

  async pollJob(id: string) {
    if (this.pollingJobs.has(id)) return
    this.pollingJobs.add(id)
    try {
      const job = await jobsService.get(id)
      runInAction(() => {
        this.pollTimers.delete(id)
        this.pollAttempts.delete(id)
        this.jobs = [job, ...this.jobs.filter((item) => item.id !== job.id)]
      })
      if (job.status === 'queued' || job.status === 'running') {
        runInAction(() => this.scheduleJobPoll(id, 5000))
      } else {
        runInAction(() => { this.pollTimers.delete(id); this.pollAttempts.delete(id) })
        runInAction(() => { this.notice = job.status === 'completed' ? 'Generation is complete.' : 'Generation could not be completed.'; this.error = job.error_message || '' })
        await Promise.allSettled([this.loadNews(), this.loadDigests(), this.loadReports(), this.loadNotifications(), this.loadJobs()])
      }
    } catch (error) {
      const attempt = (this.pollAttempts.get(id) || 0) + 1
      runInAction(() => {
        this.pollAttempts.set(id, attempt)
        this.error = errorMessage(error)
        this.scheduleJobPoll(id, Math.min(30000, 5000 * 2 ** Math.min(attempt - 1, 3)))
      })
    } finally {
      this.pollingJobs.delete(id)
    }
  }

  watchJobs() {
    const active = this.jobs.filter((job) => job.status === 'queued' || job.status === 'running')
    active.forEach((job) => { if (!this.pollTimers.has(job.id)) this.scheduleJobPoll(job.id, 5000) })
  }

  scheduleJobPoll(id: string, delay: number) {
    const existing = this.pollTimers.get(id)
    if (existing) clearTimeout(existing)
    this.pollTimers.set(id, setTimeout(() => { void this.pollJob(id) }, delay))
  }

  async semanticSearch(query: string) {
    this.searchQuery = query; this.error = ''; this.setBusy('search', true)
    try { const result = await searchService.semantic(query); runInAction(() => { this.searchResults = result }) }
    catch (error) { runInAction(() => { this.error = errorMessage(error) }) }
    finally { runInAction(() => this.setBusy('search', false)) }
  }

  async markRead(id: number) {
    try { const updated = await notificationsService.markRead(id); runInAction(() => { this.notifications = this.notifications.map((item) => item.id === id ? updated : item) }) }
    catch (error) { runInAction(() => { this.error = errorMessage(error) }) }
  }
  async markAllRead() {
    try { await notificationsService.markAllRead(); runInAction(() => { this.notifications = this.notifications.map((item) => ({ ...item, read_at: item.read_at || new Date().toISOString() })) }) }
    catch (error) { runInAction(() => { this.error = errorMessage(error) }) }
  }
  clearMessages() { this.error = ''; this.notice = '' }
  reset() {
    this.pollTimers.forEach((timer) => clearTimeout(timer)); this.pollTimers.clear()
    this.pollingJobs.clear(); this.pollAttempts.clear()
    this.topics = []; this.preference = null; this.articles = []; this.digests = []; this.reports = []; this.jobs = []; this.notifications = []; this.searchResults = []; this.error = ''; this.notice = ''
  }
}
