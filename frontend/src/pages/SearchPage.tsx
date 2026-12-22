import { FormEvent, useState } from 'react'
import { observer } from 'mobx-react-lite'
import { Link } from 'react-router-dom'
import { EmptyState } from '../components/EmptyState'
import { useStores } from '../stores/context'

export const SearchPage = observer(function SearchPage() {
  const { workspace } = useStores(); const [query, setQuery] = useState('')
  const submit = (event: FormEvent) => { event.preventDefault(); if (query.trim()) void workspace.semanticSearch(query.trim()) }
  return <>
    <section className="search-hero"><div className="search-emblem">⌕<span>✳</span></div><div className="eyebrow">ASK YOUR KNOWLEDGE BASE</div><h2>Find the thread<br />you <em>remember.</em></h2><p>Search across your news and research using the meaning behind your question.</p><form className="semantic-form" onSubmit={submit}><span>⌕</span><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Try “what’s changing in AI regulation?”" maxLength={2000} required /><button className="button button-accent" disabled={workspace.busy.has('search')}>{workspace.busy.has('search') ? 'Searching…' : 'Search'} <span>↗</span></button></form><small>PRIVATE RESEARCH STAYS PRIVATE · RESULTS ARE PERSONAL TO YOU</small></section>
    <div className="section-heading search-results-heading"><div><div className="eyebrow">YOUR LIBRARY</div><h3>{workspace.searchQuery ? `Results for “${workspace.searchQuery}”` : 'Your semantic results'} <span className="heading-count">{workspace.searchResults.length}</span></h3></div></div>
    {workspace.searchResults.length === 0 ? <EmptyState icon="⌕" title={workspace.searchQuery ? 'No matching documents yet' : 'Ask a question to begin'} body={workspace.searchQuery ? 'Try a broader phrase or search again after generating more content.' : 'Your query will search shared news alongside your own private research reports.'} /> : <div className="search-result-list">{workspace.searchResults.map((result) => { const isResearch = result.metadata.kind === 'research'; return <article className="search-result" key={result.id}><div className="search-result-meta"><span className={`result-type ${isResearch ? 'result-research' : ''}`}>{isResearch ? 'RESEARCH REPORT' : 'NEWS ARTICLE'}</span><span>{result.metadata.topic}</span><span className="match-score">{Math.max(0, Math.round((1 - result.distance) * 100))}% match</span></div><p>{result.text}</p>{isResearch ? <Link to="/app/research">Open in your research desk <span>↗</span></Link> : result.metadata.url && <a href={result.metadata.url} target="_blank" rel="noreferrer">Open source <span>↗</span></a>}</article>})}</div>}
  </>
})
