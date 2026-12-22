import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios'

const baseURL = import.meta.env.VITE_API_BASE_URL || 'https://ai-intelligence-hub-tskw.onrender.com/api'

export const http = axios.create({ baseURL, headers: { 'Content-Type': 'application/json' } })

type RetriableConfig = InternalAxiosRequestConfig & { _retried?: boolean }
let refreshPromise: Promise<string | null> | null = null

http.interceptors.request.use((config) => {
  const token = localStorage.getItem('signal.access')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

http.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const config = error.config as RetriableConfig | undefined
    if (error.response?.status !== 401 || !config || config._retried || config.url?.includes('/auth/')) {
      return Promise.reject(error)
    }
    const refresh = localStorage.getItem('signal.refresh')
    if (!refresh) return Promise.reject(error)
    config._retried = true
    refreshPromise ??= axios.post(`${baseURL}/auth/refresh/`, { refresh }).then(({ data }) => {
      localStorage.setItem('signal.access', data.access)
      if (data.refresh) localStorage.setItem('signal.refresh', data.refresh)
      return data.access as string
    }).catch(() => {
      localStorage.removeItem('signal.access')
      localStorage.removeItem('signal.refresh')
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
    const data = error.response?.data as { error?: { message?: string }; detail?: string; error_message?: string } | undefined
    return data?.error?.message || data?.detail || data?.error_message || error.message || 'Something went wrong.'
  }
  return error instanceof Error ? error.message : 'Something went wrong.'
}
