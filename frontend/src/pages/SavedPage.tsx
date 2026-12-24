import { FormEvent, useEffect, useState } from 'react'
import { observer } from 'mobx-react-lite'
import { Link } from 'react-router-dom'
import { EmptyState, Loading } from '../components/Feedback'
import { Icon } from '../components/Icon'
import { Picture } from '../components/Picture'
import { ReportRow } from '../components/ReportRow'
import { useStores } from '../stores/context'
import { safeUrl } from '../utils'

const filters = ['All', 'Stories', 'Answers'] as const

export const SavedPage = observer(function SavedPage() {
  const { workspace } = useStores()
  const [query, setQuery] = useState(workspace.searchQuery)
  const [filter, setFilter] = useState<(typeof filters)[number]>('All')
  useEffect(() => { void workspace.loadSaved(); void workspace.loadReports() }, [workspace])

  const submit = (event: FormEvent) => { event.preventDefault(); void workspace.search(query.trim()) }
  const clear = () => { setQuery(''); void workspace.search('') }
  const searching = Boolean(workspace.searchQuery)
  const results = workspace.searchResults.filter((item) => filter === 'All' || (filter === 'Stories') === (item.kind === 'news'))
  const stories = filter === 'Answers' ? [] : workspace.savedArticles
  const answers = filter === 'Stories' ? [] : workspace.reports

  return <div className="column">
    <header className="page-head stacked"><h1>Saved</h1><p className="muted">Stories you kept and answers you asked for.</p></header>
    <form className="ask-inline" onSubmit={submit}>
      <input className="input" value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search your news and answers" aria-label="Search your news and answers" maxLength={200} />
      <button className="button" aria-label="Search"><Icon name="search" /></button>
    </form>
    <div className="chips">
      {filters.map((item) => <button key={item} className="chip" aria-pressed={filter === item} onClick={() => setFilter(item)}>{item}</button>)}
      {searching && <button className="chip" onClick={clear}>Clear search</button>}
    </div>

    {searching ? (workspace.busy.has('search') ? <Loading label="Searching" />
      : results.length === 0 ? <EmptyState title="Nothing found" body="Try fewer or different words." />
      : results.map((result) => {
        const body = <><Picture src={result.image_url} /><span><strong>{result.title}</strong><em>{result.snippet}</em><small>{result.kind === 'news' ? 'Story' : 'Answer'} · {result.topic}</small></span></>
        return result.kind === 'research'
          ? <Link key={result.id} className="card row" to={`/app/answer/${result.record_id}`}>{body}</Link>
          : <a key={result.id} className="card row" href={safeUrl(result.url) ? result.url : undefined} target="_blank" rel="noreferrer">{body}</a>
      }))
    : <>
      {stories.map((article) => <div key={article.id} className="saved-item">
        <a className="card row" href={safeUrl(article.url) ? article.url : undefined} target="_blank" rel="noreferrer">
          <Picture src={article.image_url} /><span><strong>{article.title}</strong><small>Story · {article.topic}</small></span>
        </a>
        <button className="icon-button" onClick={() => void workspace.toggleSaved(article)} aria-label={`Remove ${article.title} from saved`}><Icon name="saved" filled /></button>
      </div>)}
      {answers.map((report) => <ReportRow key={report.id} report={report} />)}
      {stories.length + answers.length === 0 && (workspace.busy.has('saved') || workspace.busy.has('reports') ? <Loading /> : <EmptyState title="Nothing saved yet" body="Press Save on a story, or ask a question, and it will show up here." />)}
    </>}
  </div>
})
