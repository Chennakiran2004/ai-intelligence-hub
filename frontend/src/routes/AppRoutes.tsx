import { Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from '../components/AppShell'
import { ProtectedRoute } from './ProtectedRoute'
import { LoginPage } from '../pages/LoginPage'
import { RegisterPage } from '../pages/RegisterPage'
import { NewsPage } from '../pages/NewsPage'
import { ResearchPage } from '../pages/ResearchPage'
import { SearchPage } from '../pages/SearchPage'
import { PreferencesPage } from '../pages/PreferencesPage'
import { NotificationsPage } from '../pages/NotificationsPage'

export function AppRoutes() {
  return <Routes>
    <Route path="/login" element={<LoginPage />} />
    <Route path="/register" element={<RegisterPage />} />
    <Route element={<ProtectedRoute />}><Route path="/app" element={<AppShell />}>
      <Route index element={<Navigate to="news" replace />} />
      <Route path="news" element={<NewsPage />} />
      <Route path="research" element={<ResearchPage />} />
      <Route path="search" element={<SearchPage />} />
      <Route path="preferences" element={<PreferencesPage />} />
      <Route path="notifications" element={<NotificationsPage />} />
    </Route></Route>
    <Route path="/" element={<Navigate to="/app" replace />} />
    <Route path="*" element={<Navigate to="/app" replace />} />
  </Routes>
}
