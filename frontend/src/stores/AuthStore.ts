import { makeAutoObservable, runInAction } from 'mobx'
import { authService } from '../services/auth'
import { errorMessage } from '../services/http'
import type { User } from '../types/api'
import type { RootStore } from './RootStore'

export class AuthStore {
  user: User | null = null
  loading = false
  initialized = false
  error = ''

  constructor(private root: RootStore) { makeAutoObservable(this, {}, { autoBind: true }) }

  get isAuthenticated() { return Boolean(this.user && localStorage.getItem('signal.access')) }

  async bootstrap() {
    const token = localStorage.getItem('signal.access')
    if (!token) { this.initialized = true; return }
    try {
      const user = await authService.me()
      runInAction(() => { this.user = user })
      await this.root.loadWorkspace()
    } catch {
      this.logout()
    } finally {
      runInAction(() => { this.initialized = true })
    }
  }

  async login(username: string, password: string) {
    this.loading = true; this.error = ''
    try {
      const tokens = await authService.login(username, password)
      localStorage.setItem('signal.access', tokens.access)
      localStorage.setItem('signal.refresh', tokens.refresh)
      const user = await authService.me()
      runInAction(() => { this.user = user; this.initialized = true })
      await this.root.loadWorkspace()
      return true
    } catch (error) { runInAction(() => { this.error = errorMessage(error) }); return false }
    finally { runInAction(() => { this.loading = false }) }
  }

  async register(username: string, email: string, password: string, password2: string) {
    this.loading = true; this.error = ''
    try {
      await authService.register(username, email, password, password2)
      return await this.login(username, password)
    } catch (error) { runInAction(() => { this.error = errorMessage(error) }); return false }
    finally { runInAction(() => { this.loading = false }) }
  }

  logout() {
    localStorage.removeItem('signal.access'); localStorage.removeItem('signal.refresh')
    this.user = null; this.root.reset()
  }
}
