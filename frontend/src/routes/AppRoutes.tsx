import { Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from '../components/AppShell'
import { ProtectedRoute } from './ProtectedRoute'
import { AuthPage } from '../pages/AuthPage'
import { NewsPage } from '../pages/NewsPage'
import { AskPage } from '../pages/AskPage'
import { AnswerPage } from '../pages/AnswerPage'
import { SavedPage } from '../pages/SavedPage'
import { TopicsPage } from '../pages/TopicsPage'
import { AlertsPage } from '../pages/AlertsPage'

const moved = { research: 'ask', search: 'saved', preferences: 'topics', notifications: 'alerts' }

export function AppRoutes() {
  return <Routes>
    <Route path="/login" element={<AuthPage mode="login" />} />
    <Route path="/register" element={<AuthPage mode="register" />} />
    <Route element={<ProtectedRoute />}><Route path="/app" element={<AppShell />}>
      <Route index element={<Navigate to="news" replace />} />
      <Route path="news" element={<NewsPage />} />
      <Route path="ask" element={<AskPage />} />
      <Route path="answer/:id" element={<AnswerPage />} />
      <Route path="saved" element={<SavedPage />} />
      <Route path="topics" element={<TopicsPage />} />
      <Route path="alerts" element={<AlertsPage />} />
      {Object.entries(moved).map(([from, to]) => <Route key={from} path={from} element={<Navigate to={`/app/${to}`} replace />} />)}
    </Route></Route>
    <Route path="*" element={<Navigate to="/app" replace />} />
  </Routes>
}
