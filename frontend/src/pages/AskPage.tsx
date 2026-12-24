import { FormEvent, useCallback, useEffect, useRef, useState } from 'react'
import { observer } from 'mobx-react-lite'
import { useLocation, useNavigate } from 'react-router-dom'
import { Loading } from '../components/Feedback'
import { ReportRow } from '../components/ReportRow'
import { contentService } from '../services/content'
import { useStores } from '../stores/context'

const examples = ['Why does it rain more in some cities?', 'How do AI agents use tools?', 'What changed in space science this week?']

export const AskPage = observer(function AskPage() {
  const { workspace } = useStores()
  const navigate = useNavigate()
  const location = useLocation()
  const [question, setQuestion] = useState('')
  const [answering, setAnswering] = useState(false)
  const handled = useRef('')

  useEffect(() => { void workspace.loadReports() }, [workspace])

  const quick = useCallback(async (text: string) => {
    setAnswering(true); workspace.clearMessages()
    try {
      const report = await contentService.quickAnswer(text)
      if (window.location.pathname === '/app/ask') navigate(`/app/answer/${report.id}`)
      else { workspace.say('Your answer is ready. Find it under Ask.'); void workspace.loadReports() }
    } catch (error) { workspace.fail(error) }
    finally { setAnswering(false) }
  }, [navigate, workspace])

  useEffect(() => {
    const state = location.state as { question?: string; run?: boolean } | null
    if (!state?.question || handled.current === location.key) return
    handled.current = location.key
    const text = state.question.slice(0, 500)
    setQuestion(text)
    navigate(location.pathname, { replace: true, state: null })
    if (state.run) void quick(text)
  }, [location, navigate, quick])

  const submit = (event: FormEvent) => { event.preventDefault(); if (question.trim() && !answering) void quick(question.trim()) }
  const deep = () => {
    if (!question.trim()) return
    void workspace.generateResearch(question.trim())
    setQuestion('')
  }

  return <div className="column">
    <header className="page-head stacked"><h1>Ask anything</h1><p className="muted">A clear answer with pictures and sources.</p></header>
    <form className="card panel" onSubmit={submit}>
      <input className="input" value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Type your question" aria-label="Your question" maxLength={500} required />
      <div className="button-row">
        <button className="button" disabled={answering}>{answering ? 'Answering…' : 'Quick answer'}</button>
        <button className="button secondary" type="button" disabled={workspace.busy.has('generate-research') || !question.trim()} onClick={deep}>Deep research</button>
      </div>
      <p className="muted small">Quick takes a few seconds. Deep research checks claims and takes a few minutes.</p>
    </form>

    {answering && <Loading label="Searching and writing your answer" />}
    {workspace.activeResearch.length > 0 && <Loading label={`Researching ${workspace.activeResearch.length === 1 ? 'your question' : `${workspace.activeResearch.length} questions`}…`} />}

    {!answering && workspace.reports.length === 0 && <>
      <h2 className="section">Try asking</h2>
      {examples.map((example) => <button key={example} className="card example" onClick={() => setQuestion(example)}>{example}</button>)}
    </>}

    {workspace.reports.length > 0 && <>
      <h2 className="section">Your answers</h2>
      {workspace.reports.map((report) => <ReportRow key={report.id} report={report} />)}
    </>}
  </div>
})
