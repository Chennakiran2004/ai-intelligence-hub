import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import { observer } from 'mobx-react-lite'
import { AppRoutes } from './routes/AppRoutes'
import { StoreContext, useStores } from './stores/context'
import { rootStore } from './stores/RootStore'
import './styles.css'

const Bootstrap = observer(function Bootstrap() {
  const { auth } = useStores()
  React.useEffect(() => { void auth.bootstrap() }, [auth])
  return <AppRoutes />
})

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode><StoreContext.Provider value={rootStore}><BrowserRouter><Bootstrap /></BrowserRouter></StoreContext.Provider></React.StrictMode>,
)
