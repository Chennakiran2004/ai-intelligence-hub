import { observer } from 'mobx-react-lite'
import { useStores } from '../stores/context'

export const Notice = observer(function Notice() {
  const { workspace } = useStores()
  if (!workspace.error && !workspace.notice) return null
  return <div className={`notice ${workspace.error ? 'notice-error' : 'notice-success'}`} role="status"><span>{workspace.error ? '!' : '✓'}</span><div>{workspace.error || workspace.notice}</div><button onClick={() => workspace.clearMessages()} aria-label="Dismiss">×</button></div>
})
