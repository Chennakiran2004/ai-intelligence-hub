import { http } from './http'
import type { Tokens, User } from '../types/api'

export const authService = {
  async login(username: string, password: string) {
    const { data } = await http.post<Tokens>('/auth/login/', { username, password })
    return data
  },
  async register(username: string, email: string, password: string, password2: string) {
    const { data } = await http.post<User>('/auth/register/', { username, email, password, password2 })
    return data
  },
  async me() {
    const { data } = await http.get<User>('/auth/me/')
    return data
  },
}
