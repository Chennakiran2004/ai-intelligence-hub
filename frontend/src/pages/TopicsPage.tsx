import { FormEvent, useEffect, useState } from 'react'
import { observer } from 'mobx-react-lite'
import { Loading } from '../components/Feedback'
import { useStores } from '../stores/context'

const MAX_TOPICS = 8

export const TopicsPage = observer(function TopicsPage() {
  const { workspace, auth } = useStores()
  const { preference } = workspace
  const [selected, setSelected] = useState<string[]>(preference?.topics ?? [])
  const [daily, setDaily] = useState(preference?.daily_digest_enabled ?? true)
  const [custom, setCustom] = useState('')

  useEffect(() => { if (!workspace.preference) void workspace.loadTopicsAndPreferences() }, [workspace])
  useEffect(() => { if (preference) { setSelected(preference.topics); setDaily(preference.daily_digest_enabled) } }, [preference])

  if (!preference) return <div className="column"><Loading label="Loading your topics" /></div>

  const all = [...new Set([...workspace.topics, ...preference.topics, ...selected])]
  const full = selected.length >= MAX_TOPICS
  const toggle = (topic: string) => setSelected((list) => list.includes(topic) ? list.filter((item) => item !== topic) : [...list, topic])
  const add = (event: FormEvent) => {
    event.preventDefault()
    const name = custom.trim().replace(/\s+/g, ' ')
    if (!name || full) return
    const existing = all.find((topic) => topic.toLowerCase() === name.toLowerCase()) ?? name
    setSelected((list) => list.includes(existing) ? list : [...list, existing])
    setCustom('')
  }

  return <div className="column">
    <header className="page-head stacked"><h1>Your topics</h1><p className="muted">Pick up to {MAX_TOPICS}. {selected.length} chosen.</p></header>
    <div className="topic-grid">{all.map((topic) => <label key={topic} className="topic">
      <input type="checkbox" checked={selected.includes(topic)} disabled={full && !selected.includes(topic)} onChange={() => toggle(topic)} />{topic}
    </label>)}</div>
    <form className="ask-inline" onSubmit={add}>
      <input className="input" value={custom} onChange={(e) => setCustom(e.target.value)} placeholder="Add your own topic" aria-label="Add your own topic" maxLength={40} disabled={full} />
      <button className="button secondary" disabled={full || !custom.trim()}>Add</button>
    </form>
    <label className="card setting"><span><strong>Daily summary</strong><small>Prepare my news automatically every day</small></span><input type="checkbox" role="switch" checked={daily} onChange={(e) => setDaily(e.target.checked)} /></label>
    <button className="button" disabled={workspace.busy.has('saving')} onClick={() => void workspace.savePreferences(selected, daily)}>{workspace.busy.has('saving') ? 'Saving…' : 'Save changes'}</button>
    <div className="card setting"><span><strong>{auth.user?.username}</strong><small>{auth.user?.email}</small></span><button className="button secondary" onClick={() => auth.logout()}>Sign out</button></div>
  </div>
})
