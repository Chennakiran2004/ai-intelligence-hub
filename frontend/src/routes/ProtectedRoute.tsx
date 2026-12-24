import { useEffect, useState } from 'react'
import { Navigate, Outlet } from 'react-router-dom'
import { observer } from 'mobx-react-lite'
import { useStores } from '../stores/context'
import { EmptyState, Loading } from '../components/Feedback'

export const ProtectedRoute = observer(function ProtectedRoute() {
  const { auth } = useStores()
  const [slow, setSlow] = useState(false)
  useEffect(() => { const timer = setTimeout(() => setSlow(true), 4000); return () => clearTimeout(timer) }, [])

  if (!auth.initialized) return <div className="splash"><Loading label={slow ? 'Waking up the server. This can take a minute.' : 'Opening Intelligence Hub'} /></div>
  if (auth.unreachable) return <div className="splash"><EmptyState title="Can’t reach the server" body="Check your connection and try again." action={<button className="button" onClick={() => void auth.bootstrap()}>Try again</button>} /></div>
  return auth.isAuthenticated ? <Outlet /> : <Navigate to="/login" replace />
})
