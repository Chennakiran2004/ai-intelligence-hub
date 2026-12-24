import { useEffect } from 'react'
import { observer } from 'mobx-react-lite'
import { Link } from 'react-router-dom'
import { EmptyState } from '../components/Feedback'
import { useStores } from '../stores/context'
import { timeAgo } from '../utils'
import type { Notification } from '../types/api'

const target = (item: Notification) => item.link.startsWith('/app/') ? item.link : item.kind.includes('research') ? '/app/ask' : '/app/news'

export const AlertsPage = observer(function AlertsPage() {
  const { workspace } = useStores()
  useEffect(() => { void workspace.loadNotifications() }, [workspace])

  return <div className="column">
    <header className="page-head"><h1>Alerts</h1>{workspace.unreadCount > 0 && <button className="button secondary head-actions" onClick={() => void workspace.markAllRead()}>Mark all read</button>}</header>
    {workspace.notifications.length === 0 && <EmptyState title="Nothing new" body="We will tell you when your news or research is ready." />}
    {workspace.notifications.map((item) => <Link key={item.id} to={target(item)} className={`card alert ${item.read_at ? '' : 'unread'}`} onClick={() => { if (!item.read_at) void workspace.markRead(item.id) }}>
      <strong>{item.title}</strong><span>{item.message}</span><small>{timeAgo(item.created_at)}{item.read_at ? '' : ' · New'}</small>
    </Link>)}
  </div>
})
