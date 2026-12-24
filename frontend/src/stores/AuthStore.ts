import { makeAutoObservable, runInAction } from 'mobx'
import axios from 'axios'
import { authService } from '../services/auth'
import { errorMessage } from '../services/http'
import type { User } from '../types/api'
import type { RootStore } from './RootStore'

export class AuthStore {
  user: User | null = null
  loading = false
  initialized = false
  unreachable = false
  error = ''

  constructor(private root: RootStore) {
    makeAutoObservable(this, {}, { autoBind: true })
    window.addEventListener('auth:expired', () => this.logout())
  }

  get isAuthenticated() { return Boolean(this.user) }

  async bootstrap() {
    this.unreachable = false
    if (!localStorage.getItem('signal.access')) { this.initialized = true; return }
    this.initialized = false
    try {
      const user = await authService.me()
      runInAction(() => { this.user = user })
      this.root.loadWorkspace()
    } catch (error) {
      const rejected = axios.isAxiosError(error) && error.response?.status === 401
      runInAction(() => { if (rejected) this.logout(); else this.unreachable = true })
    } finally {
      runInAction(() => { this.initialized = true })
    }
  }

  private async signIn(username: string, password: string) {
    const tokens = await authService.login(username, password)
    localStorage.setItem('signal.access', tokens.access)
    localStorage.setItem('signal.refresh', tokens.refresh)
    const user = await authService.me()
    runInAction(() => { this.user = user; this.initialized = true; this.unreachable = false })
    this.root.loadWorkspace()
  }

  async login(username: string, password: string) {
    this.loading = true; this.error = ''
    try { await this.signIn(username, password); return true }
    catch (error) { runInAction(() => { this.error = errorMessage(error) }); return false }
    finally { runInAction(() => { this.loading = false }) }
  }

  async register(username: string, email: string, password: string, password2: string) {
    this.loading = true; this.error = ''
    try { await authService.register(username, email, password, password2); await this.signIn(username, password); return true }
    catch (error) { runInAction(() => { this.error = errorMessage(error) }); return false }
    finally { runInAction(() => { this.loading = false }) }
  }

  clearError() { this.error = '' }

  logout() {
    localStorage.removeItem('signal.access'); localStorage.removeItem('signal.refresh')
    this.user = null; this.unreachable = false; this.root.reset()
  }
}
