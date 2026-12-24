import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { FactCheckList } from '../components/FactCheck'
import { EmptyState, Loading } from '../components/Feedback'
import { Icon } from '../components/Icon'
import { Picture } from '../components/Picture'
import { RichText } from '../components/RichText'
import { contentService } from '../services/content'
import { errorMessage } from '../services/http'
import { domain, safeUrl } from '../utils'
import type { ResearchReport } from '../types/api'

export function AnswerPage() {
  const { id = '' } = useParams()
  const [report, setReport] = useState<ResearchReport | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let current = true
    setReport(null); setError('')
    contentService.report(id).then((data) => { if (current) setReport(data) }).catch((reason) => { if (current) setError(errorMessage(reason)) })
    return () => { current = false }
  }, [id])

  const back = <Link className="back" to="/app/ask"><Icon name="back" />Ask</Link>
  if (error) return <div className="column">{back}<EmptyState title="Could not open this answer" body={error} /></div>
  if (!report) return <div className="column">{back}<Loading label="Opening your answer" /></div>

  const [picture, ...others] = report.images
  return <article className="column">
    {back}
    {picture && <figure className="hero">
      <Picture src={picture.url} alt={picture.description} eager />
      {picture.description && <figcaption>{picture.description}</figcaption>}
    </figure>}
    <h1>{report.title || report.topic}</h1>
    {report.summary && <p className="in-short"><strong>In short:</strong> {report.summary}</p>}
    {report.key_findings.length > 0 && <section className="card panel"><h2>Key points</h2><ul className="points">{report.key_findings.map((point, index) => <li key={index}>{point}</li>)}</ul></section>}
    {others.length > 0 && <div className="gallery">{others.map((image) => <Picture key={image.url} src={image.url} alt={image.description} />)}</div>}
    {report.full_report && (report.mode === 'deep' && report.summary
      ? <details className="card panel"><summary>Read the full report</summary><RichText text={report.full_report} /></details>
      : <section className="card panel"><RichText text={report.full_report} /></section>)}
    {report.fact_check.length > 0 && <details className="card panel"><summary>Fact check ({report.fact_check.length} claims)</summary><FactCheckList claims={report.fact_check} /></details>}
    {report.sources.length > 0 && <section className="card panel"><h2>Sources</h2><ul className="sources">{report.sources.filter((source) => safeUrl(source.url)).map((source) => <li key={source.url}><a href={source.url} target="_blank" rel="noreferrer">{source.title || domain(source.url)}</a><small>{domain(source.url)}</small></li>)}</ul></section>}
  </article>
}
