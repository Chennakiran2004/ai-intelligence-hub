import { http } from './http'
import type { Notification, Paginated } from '../types/api'

export const notificationsService = {
  async list(unread = false) {
    const { data } = await http.get<Paginated<Notification> | Notification[]>(unread ? '/notifications/unread/' : '/notifications/')
    return Array.isArray(data) ? data : data.results
  },
  async markRead(id: number) {
    const { data } = await http.patch<Notification>(`/notifications/${id}/read/`)
    return data
  },
  async markAllRead() {
    await http.post('/notifications/mark-all-read/')
  },
}
