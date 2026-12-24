import { useEffect } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { observer } from 'mobx-react-lite'
import { Icon } from './Icon'
import { useStores } from '../stores/context'

const links = [
  { to: '/app/news', label: 'News', icon: 'news' },
  { to: '/app/ask', label: 'Ask', icon: 'ask' },
  { to: '/app/saved', label: 'Saved', icon: 'saved' },
  { to: '/app/topics', label: 'Topics', icon: 'topics' },
  { to: '/app/alerts', label: 'Alerts', icon: 'alerts' },
] as const

export const AppShell = observer(function AppShell() {
  const { workspace } = useStores()
  const { pathname } = useLocation()

  useEffect(() => { window.scrollTo(0, 0) }, [pathname])
  useEffect(() => {
    if (!workspace.notice) return
    const timer = setTimeout(() => workspace.clearMessages(), 6000)
    return () => clearTimeout(timer)
  }, [workspace.notice, workspace])

  return <div className="frame">
    <nav className="nav" aria-label="Main">
      <strong className="brand">Intelligence Hub</strong>
      {links.map((link) => <NavLink key={link.to} to={link.to} className="nav-link">
        <Icon name={link.icon} />
        <span>{link.label}</span>
        {link.to === '/app/alerts' && workspace.unreadCount > 0 && <b className="count" aria-label={`${workspace.unreadCount} unread`}>{workspace.unreadCount}</b>}
      </NavLink>)}
    </nav>
    <main className="main">
      {(workspace.error || workspace.notice) && <div className={`toast ${workspace.error ? 'toast-error' : ''}`} role="status">
        <span>{workspace.error || workspace.notice}</span>
        <button onClick={() => workspace.clearMessages()} aria-label="Dismiss"><Icon name="close" /></button>
      </div>}
      <Outlet />
    </main>
  </div>
})
