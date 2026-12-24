import { Link } from 'react-router-dom'
import { Picture } from './Picture'
import { timeAgo } from '../utils'
import type { ReportSummary } from '../types/api'

export function ReportRow({ report }: { report: ReportSummary }) {
  return <Link className="card row" to={`/app/answer/${report.id}`}>
    <Picture src={report.images[0]?.url} />
    <span><strong>{report.title || report.topic}</strong><small>{report.mode === 'quick' ? 'Quick answer' : 'Deep research'} · {timeAgo(report.created_at)}</small></span>
  </Link>
}
