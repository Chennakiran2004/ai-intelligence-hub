import { Navigate, Outlet } from 'react-router-dom'
import { observer } from 'mobx-react-lite'
import { useStores } from '../stores/context'
import { Loading } from '../components/Loading'

export const ProtectedRoute = observer(function ProtectedRoute() {
  const { auth } = useStores()
  if (!auth.initialized) return <Loading label="Preparing your workspace" />
  return auth.isAuthenticated ? <Outlet /> : <Navigate to="/login" replace />
})
