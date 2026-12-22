import { NavLink } from 'react-router-dom'
import { Brand } from './Brand'
import { observer } from 'mobx-react-lite'
import { useStores } from '../stores/context'

const links = [
  { to: '/app/news', label: 'Daily brief', icon: '◷' },
  { to: '/app/research', label: 'Deep research', icon: '⌕' },
  { to: '/app/search', label: 'Knowledge search', icon: '⌕' },
]

export const Sidebar = observer(function Sidebar() {
  const { workspace } = useStores()
  return <aside className="sidebar">
    <Brand />
    <div className="workspace-switch"><span className="workspace-avatar">S</span><span><strong>Signal workspace</strong><small>Personal intelligence</small></span><span className="chevron">⌄</span></div>
    <div className="nav-label">WORKSPACE</div>
    <nav className="side-nav">{links.map((link) => <NavLink key={link.to} to={link.to} className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}><span className="nav-icon">{link.icon}</span>{link.label}{link.to === '/app/news' && <span className="nav-count">{workspace.articles.length || ''}</span>}</NavLink>)}</nav>
    <div className="nav-label library-label">YOUR LIBRARY</div>
    <nav className="side-nav">
      <NavLink to="/app/notifications" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}><span className="nav-icon">◉</span>Notifications{workspace.unreadCount > 0 && <span className="unread-dot" />}</NavLink>
      <NavLink to="/app/preferences" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}><span className="nav-icon">⚙</span>Preferences</NavLink>
    </nav>
    <div className="sidebar-bottom"><div className="plan-card"><span className="plan-spark">✳</span><strong>Your signal is getting sharper.</strong><p>Pick the topics you care about to personalize your daily brief.</p><NavLink to="/app/preferences">Tune your feed <span>↗</span></NavLink></div><div className="sidebar-foot"><span className="online-dot" /> All systems operational <span className="version">v1.0</span></div></div>
  </aside>
})
