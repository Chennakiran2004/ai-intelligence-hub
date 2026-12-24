import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'

const baseURL = import.meta.env.VITE_API_BASE_URL || 'https://ai-intelligence-hub-tskw.onrender.com/api'

export const http = axios.create({ baseURL, timeout: 90_000, headers: { 'Content-Type': 'application/json' } })

const PUBLIC_PATHS = ['/auth/login/', '/auth/register/', '/auth/refresh/']
const isPublic = (url?: string) => PUBLIC_PATHS.some((path) => url?.includes(path))

type RetriableConfig = InternalAxiosRequestConfig & { _retried?: boolean }
let refreshPromise: Promise<string | null> | null = null

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('signal.access')
  if (token && !isPublic(config.url)) config.headers.Authorization = `Bearer ${token}`
  return config
})

http.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const config = error.config as RetriableConfig | undefined
    if (error.response?.status !== 401 || !config || config._retried || isPublic(config.url)) {
      return Promise.reject(error)
    }
    const refresh = localStorage.getItem('signal.refresh')
    if (!refresh) { window.dispatchEvent(new Event('auth:expired')); return Promise.reject(error) }
    config._retried = true
    refreshPromise ??= axios.post(`${baseURL}/auth/refresh/`, { refresh }).then(({ data }) => {
      localStorage.setItem('signal.access', data.access)
      if (data.refresh) localStorage.setItem('signal.refresh', data.refresh)
      return data.access as string
    }).catch((refreshError: AxiosError) => {
      if (refreshError.response && [400, 401].includes(refreshError.response.status)) {
        window.dispatchEvent(new Event('auth:expired'))
      }
      return null
    }).finally(() => { refreshPromise = null })
    const token = await refreshPromise
    if (!token) return Promise.reject(error)
    config.headers.Authorization = `Bearer ${token}`
    return http(config)
  },
)

export function errorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    type Details = Record<string, unknown> | null | undefined
    const data = error.response?.data as { error?: string | { message?: string; details?: Details }; detail?: string } | undefined
    if (!error.response) return 'Can’t reach the server. It may be waking up, so try again in a minute.'
    if (typeof data?.error === 'string') return data.error
    const field = data?.error?.details && Object.values(data.error.details)[0]
    if (Array.isArray(field) && typeof field[0] === 'string') return field[0]
    return data?.error?.message || data?.detail || error.message || 'Something went wrong.'
  }
  return error instanceof Error ? error.message : 'Something went wrong.'
}
