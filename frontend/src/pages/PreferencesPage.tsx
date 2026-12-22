import { useEffect, useState } from 'react'
import { observer } from 'mobx-react-lite'
import { Loading } from '../components/Loading'
import { useStores } from '../stores/context'

export const PreferencesPage = observer(function PreferencesPage() {
  const { workspace } = useStores(); const [selected, setSelected] = useState<string[]>([]); const [digestEnabled, setDigestEnabled] = useState(true)
  useEffect(() => { void workspace.loadTopicsAndPreferences() }, [])
  useEffect(() => { if (workspace.preference) { setSelected(workspace.preference.topics); setDigestEnabled(workspace.preference.daily_digest_enabled) } }, [workspace.preference?.updated_at])
  const toggle = (topic: string) => setSelected((current) => current.includes(topic) ? current.filter((item) => item !== topic) : [...current, topic])
  if (workspace.busy.has('preferences') && workspace.topics.length === 0) return <Loading label="Loading your preferences" />
  const groups = [
    { name: 'Technology', items: ['Artificial Intelligence', 'Machine Learning', 'Generative AI', 'AI Agents', 'Cybersecurity', 'Web Development', 'Programming', 'Cloud Computing'] },
    { name: 'Ideas & industry', items: ['Startups', 'Business', 'Finance', 'Science', 'Technology'] },
    { name: 'Frontiers', items: ['Space Technology', 'Robotics'] },
  ]
  return <>
    <section className="preferences-intro"><div className="eyebrow">MAKE IT YOURS</div><h2>A better brief starts<br />with <em>your curiosity.</em></h2><p>Choose the subjects you want to follow. Your daily news and digest will be shaped around them.</p><div className="selection-counter"><span>{selected.length.toString().padStart(2, '0')}</span> TOPICS SELECTED <i /></div></section>
    <div className="topic-groups">{groups.map((group) => <section className="topic-group" key={group.name}><div className="topic-group-title"><h3>{group.name}</h3><span>{group.items.filter((topic) => workspace.topics.includes(topic)).length.toString().padStart(2, '0')} TOPICS</span></div><div className="topic-options">{group.items.filter((topic) => workspace.topics.includes(topic)).map((topic) => <button key={topic} className={`topic-option ${selected.includes(topic) ? 'selected' : ''}`} onClick={() => toggle(topic)}><span className="topic-check">{selected.includes(topic) ? '✓' : '+'}</span>{topic}</button>)}</div></section>)}</div>
    <section className="digest-setting"><div className="digest-setting-icon">◷</div><div><strong>Your daily digest</strong><p>Generate a personalized digest automatically each day.</p></div><button className={`switch ${digestEnabled ? 'on' : ''}`} role="switch" aria-checked={digestEnabled} onClick={() => setDigestEnabled((value) => !value)}><span /></button></section>
    <div className="preferences-footer"><span>Changes are saved to your personal workspace.</span><button className="button button-dark" disabled={workspace.busy.has('preferences')} onClick={() => void workspace.savePreferences(selected, digestEnabled)}>{workspace.busy.has('preferences') ? 'Saving…' : 'Save preferences'} <span>↗</span></button></div>
  </>
})
