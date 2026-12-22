import { Outlet } from 'react-router-dom'
import { Sidebar } from './Sidebar'
import { Topbar } from './Topbar'
import { Notice } from './Notice'

export function AppShell() {
  return <div className="app-frame"><Sidebar /><main className="main-area"><Topbar /><div className="page-content"><Notice /><Outlet /></div></main></div>
}
