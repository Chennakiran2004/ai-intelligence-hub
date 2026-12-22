import { observer } from 'mobx-react-lite'
import { Link, useLocation } from 'react-router-dom'
import { useStores } from '../stores/context'

const titles: Record<string, { title: string; eyebrow: string }> = {
  '/app/news': { title: 'Your daily brief', eyebrow: 'THE SIGNAL / TODAY' },
  '/app/research': { title: 'Deep research', eyebrow: 'THE LAB / REPORTS' },
  '/app/search': { title: 'Knowledge search', eyebrow: 'THE ARCHIVE / EXPLORE' },
  '/app/preferences': { title: 'Your preferences', eyebrow: 'YOUR SIGNAL / SETTINGS' },
  '/app/notifications': { title: 'Notifications', eyebrow: 'YOUR SIGNAL / UPDATES' },
}

export const Topbar = observer(function Topbar() {
  const { pathname } = useLocation()
  const { auth, workspace } = useStores()
  const page = titles[pathname] || titles['/app/news']
  const firstName = auth.user?.username || 'there'
  return <header className="topbar"><div><div className="eyebrow">{page.eyebrow}</div><h1>{page.title}</h1></div><div className="topbar-right"><div className="date-chip"><span className="date-icon">◷</span>{new Intl.DateTimeFormat('en', { weekday: 'short', month: 'short', day: 'numeric' }).format(new Date())}</div><div className="topbar-divider" /><div className="greeting"><span className="greeting-text">Good day, <strong>{firstName}</strong></span><span className="user-avatar">{firstName.slice(0, 1).toUpperCase()}</span></div><Link to="/app/notifications" className="icon-button top-notification" aria-label="Notifications"><span>♧</span>{workspace.unreadCount > 0 && <i />}</Link><button className="logout-button" onClick={() => auth.logout()} title="Sign out">↗</button></div></header>
})
