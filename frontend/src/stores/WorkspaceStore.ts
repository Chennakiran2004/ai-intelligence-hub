import { makeAutoObservable, runInAction } from 'mobx'
import axios from 'axios'
import { contentService } from '../services/content'
import { jobsService } from '../services/jobs'
import { notificationsService } from '../services/notifications'
import { errorMessage } from '../services/http'
import type { DailyDigest, GenerationJob, NewsArticle, Notification, Preference, ReportSummary, SearchResult } from '../types/api'

const running = (job: GenerationJob) => job.status === 'queued' || job.status === 'running'

export class WorkspaceStore {
  topics: string[] = []
  preference: Preference | null = null
  articles: NewsArticle[] = []
  savedArticles: NewsArticle[] = []
  digests: DailyDigest[] = []
  reports: ReportSummary[] = []
  jobs: GenerationJob[] = []
  notifications: Notification[] = []
  searchResults: SearchResult[] = []
  searchQuery = ''
  selectedTopic = ''
  busy = new Set<string>()
  error = ''
  notice = ''
  private timers = new Map<string, ReturnType<typeof setTimeout>>()
  private attempts = new Map<string, number>()
  private session = 0
  private newsRequest = 0

  constructor() { makeAutoObservable(this, {}, { autoBind: true }) }

  get unreadCount() { return this.notifications.filter((item) => !item.read_at).length }
  get latestDigest() { return this.digests[0] }
  get generatingNews() { return this.busy.has('generate-news') || this.jobs.some((job) => job.job_type === 'news' && running(job)) }
  get activeResearch() { return this.jobs.filter((job) => job.job_type === 'research' && running(job)) }

  loadWorkspace() {
    void this.loadTopicsAndPreferences()
    void this.loadJobs()
    void this.loadNotifications()
  }

  setBusy(key: string, value: boolean) { if (value) this.busy.add(key); else this.busy.delete(key) }
  fail(error: unknown) { this.error = errorMessage(error) }
  say(notice: string) { this.notice = notice; this.error = '' }
  clearMessages() { this.error = ''; this.notice = '' }

  private async load<T>(key: string, request: () => Promise<T>, apply: (data: T) => void) {
    const session = this.session
    this.setBusy(key, true)
    try {
      const data = await request()
      if (session === this.session) runInAction(() => apply(data))
    } catch (error) {
      if (session === this.session) runInAction(() => this.fail(error))
    } finally {
      runInAction(() => this.setBusy(key, false))
    }
  }

  loadTopicsAndPreferences() {
    return this.load('preferences', () => Promise.all([contentService.topics(), contentService.preferences()]),
      ([topics, preference]) => { this.topics = topics; this.preference = preference })
  }
  loadNews() {
    const request = ++this.newsRequest
    return this.load('news', () => contentService.news({ page_size: 30, topic: this.selectedTopic || undefined }),
      (articles) => { if (request === this.newsRequest) this.articles = articles })
  }
  chooseTopic(topic: string) { this.selectedTopic = topic; this.articles = []; void this.loadNews() }
  loadSaved() { return this.load('saved', () => contentService.news({ page_size: 50, saved: true }), (data) => { this.savedArticles = data }) }
  loadDigests() { return this.load('digests', contentService.digests, (data) => { this.digests = data }) }
  loadReports() { return this.load('reports', contentService.reports, (data) => { this.reports = data }) }
  loadNotifications() { return this.load('notifications', () => notificationsService.list(), (data) => { this.notifications = data }) }
  loadJobs() {
    return this.load('jobs', jobsService.list, (data) => {
      this.jobs = data
      data.filter(running).forEach((job) => { if (!this.timers.has(job.id)) this.schedule(job.id, 4000) })
    })
  }

  async savePreferences(topics: string[], digestEnabled: boolean) {
    this.setBusy('saving', true); this.clearMessages()
    try {
      const preference = await contentService.updatePreferences({ topics, daily_digest_enabled: digestEnabled })
      runInAction(() => { this.preference = preference; this.selectedTopic = ''; this.articles = []; this.say('Your topics are saved.') })
    } catch (error) { runInAction(() => this.fail(error)) }
    finally { runInAction(() => this.setBusy('saving', false)) }
  }

  async toggleSaved(article: NewsArticle) {
    const saved = !article.saved
    const mark = (value: boolean) => runInAction(() => {
      this.articles = this.articles.map((item) => item.id === article.id ? { ...item, saved: value } : item)
      this.savedArticles = value
        ? [{ ...article, saved: true }, ...this.savedArticles.filter((item) => item.id !== article.id)]
        : this.savedArticles.filter((item) => item.id !== article.id)
    })
    mark(saved)
    try { await contentService.setSaved(article.id, saved) }
    catch (error) { mark(!saved); runInAction(() => this.fail(error)) }
  }

  private async start(key: string, request: () => Promise<{ job_id: string }>, notice: string) {
    this.setBusy(key, true); this.clearMessages()
    try {
      const queued = await request()
      runInAction(() => this.say(notice))
      await this.loadJobs()
      this.schedule(queued.job_id, 1500)
    } catch (error) { runInAction(() => this.fail(error)) }
    finally { runInAction(() => this.setBusy(key, false)) }
  }
  generateNews() { return this.start('generate-news', contentService.generateNews, 'Getting your news. This takes a few minutes.') }
  generateResearch(topic: string) {
    return this.start('generate-research', () => contentService.generateResearch(topic), 'Research started. You will get an alert when it is ready.')
  }

  private schedule(id: string, delay: number) {
    clearTimeout(this.timers.get(id))
    this.timers.set(id, setTimeout(() => { void this.poll(id) }, delay))
  }

  private async poll(id: string) {
    const session = this.session
    try {
      const job = await jobsService.get(id)
      if (session !== this.session) return
      runInAction(() => { this.jobs = [job, ...this.jobs.filter((item) => item.id !== job.id)] })
      this.attempts.delete(id)
      if (running(job)) { this.schedule(id, 4000); return }
      this.timers.delete(id)
      runInAction(() => {
        if (job.status === 'failed') this.error = job.error_message || 'That did not finish. Please try again.'
        else this.say(job.job_type === 'news' ? 'Your news is ready.' : 'Your research report is ready.')
      })
      void this.loadNotifications()
      if (job.job_type === 'news') { void this.loadNews(); void this.loadDigests() } else void this.loadReports()
    } catch (error) {
      if (session !== this.session) return
      const attempt = (this.attempts.get(id) || 0) + 1
      this.attempts.set(id, attempt)
      const missing = axios.isAxiosError(error) && error.response?.status === 404
      if (missing || attempt > 8) { this.timers.delete(id); runInAction(() => this.fail(error)); return }
      this.schedule(id, Math.min(30000, 4000 * attempt))
    }
  }

  async search(query: string) {
    this.searchQuery = query; this.searchResults = []
    if (!query) return
    await this.load('search', () => contentService.search(query),
      (results) => { if (query === this.searchQuery) this.searchResults = results })
  }

  async markRead(id: number) {
    try { const updated = await notificationsService.markRead(id); runInAction(() => { this.notifications = this.notifications.map((item) => item.id === id ? updated : item) }) }
    catch (error) { runInAction(() => this.fail(error)) }
  }
  async markAllRead() {
    try { await notificationsService.markAllRead(); runInAction(() => { this.notifications = this.notifications.map((item) => ({ ...item, read_at: item.read_at || new Date().toISOString() })) }) }
    catch (error) { runInAction(() => this.fail(error)) }
  }

  reset() {
    this.session += 1
    this.timers.forEach((timer) => clearTimeout(timer)); this.timers.clear(); this.attempts.clear()
    this.topics = []; this.preference = null; this.articles = []; this.savedArticles = []; this.digests = []; this.reports = []; this.jobs = []; this.notifications = []
    this.searchResults = []; this.searchQuery = ''; this.selectedTopic = ''; this.busy.clear(); this.clearMessages()
  }
}
