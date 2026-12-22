import { observer } from 'mobx-react-lite'
import { Link } from 'react-router-dom'
import { EmptyState } from '../components/EmptyState'
import { useStores } from '../stores/context'

export const NotificationsPage = observer(function NotificationsPage() {
  const { workspace } = useStores()
  return <>
    <section className="notifications-intro"><div><div className="eyebrow">WHAT’S NEW IN YOUR WORKSPACE</div><h2>All caught <em>up?</em></h2><p>Updates when your digest or research reports are ready.</p></div>{workspace.unreadCount > 0 && <button className="text-link" onClick={() => void workspace.markAllRead()}>Mark all as read <span>✓</span></button>}</section>
    {workspace.notifications.length === 0 ? <EmptyState icon="◉" title="Nothing new for now" body="When your digest or a research report is ready, you’ll find it here." /> : <div className="notification-list">{workspace.notifications.map((item) => <article className={`notification-item ${item.read_at ? '' : 'unread'}`} key={item.id}><span className={`notification-icon ${item.kind.includes('failed') ? 'notification-failed' : ''}`}>{item.kind.includes('failed') ? '!' : '✳'}</span><div className="notification-copy"><div className="notification-heading"><strong>{item.title}</strong>{!item.read_at && <i />}</div><p>{item.message}</p><time>{new Date(item.created_at).toLocaleString()}</time></div><div className="notification-actions"><Link to={item.kind.includes('research') ? '/app/research' : '/app/news'}>{item.kind.includes('research') ? 'View report' : 'View digest'} ↗</Link>{!item.read_at && <button aria-label="Mark as read" title="Mark as read" onClick={() => void workspace.markRead(item.id)}>✓</button>}</div></article>)}</div>}
  </>
})
