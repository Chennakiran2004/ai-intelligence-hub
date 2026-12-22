import { FormEvent, useState } from 'react'
import { observer } from 'mobx-react-lite'
import { EmptyState } from '../components/EmptyState'
import { useStores } from '../stores/context'
import type { GenerationJob } from '../types/api'

const active = (job: GenerationJob) => job.status === 'queued' || job.status === 'running'

export const ResearchPage = observer(function ResearchPage() {
  const { workspace } = useStores(); const [topic, setTopic] = useState('')
  const submit = (event: FormEvent) => { event.preventDefault(); if (topic.trim()) { void workspace.generateResearch(topic.trim()); setTopic('') } }
  const researchJobs = workspace.jobs.filter((job) => job.job_type === 'research')
  return <>
    <section className="research-hero"><div className="research-hero-art"><div className="orbit-ring ring-a"/><div className="orbit-ring ring-b"/><span className="hero-star">✳</span><span className="hero-orbit-dot"/></div><div className="research-hero-copy"><div className="eyebrow">GO BEYOND THE HEADLINES</div><h2>Follow a question<br />all the way <em>through.</em></h2><p>Turn a topic into a sourced, fact-checked research report. Your reports stay private to you.</p></div><form className="research-prompt" onSubmit={submit}><div className="prompt-icon">⌕</div><input value={topic} onChange={(e) => setTopic(e.target.value)} placeholder="What would you like to understand?" maxLength={500} required /><button className="button button-dark" disabled={workspace.busy.has('generate-research')}>{workspace.busy.has('generate-research') ? 'Queuing…' : 'Start research'} <span>↗</span></button></form><div className="prompt-foot"><span>✦</span> Multi-agent research <i /> Fact checking <i /> Source-backed reports</div></section>
    <div className="section-heading research-heading"><div><div className="eyebrow">YOUR RESEARCH DESK</div><h3>Reports & active work <span className="heading-count">{workspace.reports.length}</span></h3></div></div>
    {researchJobs.some(active) && <div className="active-job-list">{researchJobs.filter(active).map((job) => <div className="active-job" key={job.id}><span className="job-spinner"/><div><strong>Research is underway</strong><small>Started {new Date(job.created_at).toLocaleString()}</small></div><span className="status-pill status-running">{job.status}</span></div>)}</div>}
    {workspace.reports.length === 0 && !researchJobs.some(active) ? <EmptyState icon="⌕" title="Your research desk is clear" body="Start with a question above. Your completed reports will live here." /> : <div className="report-list">{workspace.reports.map((report) => <details className="report-card" key={report.id}><summary><div className="report-icon">R</div><div className="report-summary"><span className="report-date">{new Date(report.created_at).toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' })} · {report.sources.length} SOURCES</span><h4>{report.title || report.topic}</h4><p>{report.summary || report.key_findings.slice(0, 2).join(' · ') || 'Open to read your full report.'}</p></div><span className="report-chevron">⌄</span></summary><div className="report-expanded"><div className="markdown-content">{report.full_report}</div>{report.sources.length > 0 && <div className="source-list"><h5>REFERENCES</h5>{report.sources.map((source, index) => <a key={`${source.url}-${index}`} href={source.url} target="_blank" rel="noreferrer">{source.title || source.url}<span>↗</span></a>)}</div>}</div></details>)}</div>}
    {researchJobs.filter((job) => job.status === 'failed').slice(0, 3).map((job) => <div className="job-failure" key={job.id}><span>!</span><div><b>Research generation didn’t complete</b><small>{job.error_message || 'Please try again.'}</small></div></div>)}
  </>
})
