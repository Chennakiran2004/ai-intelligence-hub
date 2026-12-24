import type { NewsArticle } from '../types/api'
import { domain, safeUrl } from '../utils'

export function FactCheckList({ claims }: { claims: NewsArticle['fact_check'] }) {
  return <ul className="claims">{claims.map((claim, index) => <li key={index}>
    <span className={`badge badge-${claim.status.toLowerCase()}`}>{claim.status}</span>
    <p>{claim.claim}</p>
    <small>{claim.explanation}</small>
    {claim.sources.length > 0 && <div className="links">{claim.sources.filter(safeUrl).map((url) => <a key={url} href={url} target="_blank" rel="noreferrer">{domain(url)}</a>)}</div>}
  </li>)}</ul>
}
