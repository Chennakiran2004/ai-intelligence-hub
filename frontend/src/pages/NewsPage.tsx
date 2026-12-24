import { FormEvent, useEffect, useRef, useState } from 'react'
import { observer } from 'mobx-react-lite'
import { Link, useNavigate } from 'react-router-dom'
import { EmptyState, Loading } from '../components/Feedback'
import { Icon } from '../components/Icon'
import { Picture } from '../components/Picture'
import { RichText } from '../components/RichText'
import { StoryCard } from '../components/StoryCard'
import { useMediaQuery } from '../hooks'
import { useStores } from '../stores/context'

export const NewsPage = observer(function NewsPage() {
  const { workspace } = useStores()
  const navigate = useNavigate()
  const wide = useMediaQuery('(min-width: 1100px)')
  const [chosen, setChosen] = useState<number | null>(null)
  const [position, setPosition] = useState(0)
  const [showSummary, setShowSummary] = useState(false)
  const [question, setQuestion] = useState('')
  const feed = useRef<HTMLDivElement>(null)

  useEffect(() => { void workspace.loadNews(); void workspace.loadDigests() }, [workspace])

  const { articles, preference, selectedTopic, latestDigest } = workspace
  const current = articles.find((item) => item.id === chosen) ?? articles[0]

  useEffect(() => {
    if (wide || !feed.current) return
    const watcher = new IntersectionObserver((entries) => {
      entries.forEach((entry) => { if (entry.isIntersecting) setPosition(Number((entry.target as HTMLElement).dataset.index)) })
    }, { rootMargin: '-40% 0px -55% 0px' })
    feed.current.querySelectorAll('[data-index]').forEach((node) => watcher.observe(node))
    return () => watcher.disconnect()
  }, [wide, articles])

  const ask = (event: FormEvent) => {
    event.preventDefault()
    if (question.trim()) navigate('/app/ask', { state: { question: question.trim(), run: true } })
  }

  const noTopics = preference && preference.topics.length === 0

  return <div className={`news ${wide ? 'news-wide' : ''}`}>
    <div className="news-column">
      <header className="page-head">
        <h1>Today</h1>
        {!wide && articles.length > 0 && <span className="muted">{position + 1} of {articles.length}</span>}
        <div className="head-actions">
          {latestDigest && <button className="button secondary" onClick={() => setShowSummary((value) => !value)} aria-expanded={showSummary}>Daily summary</button>}
          <button className="button" disabled={workspace.generatingNews || Boolean(noTopics)} onClick={() => void workspace.generateNews()}>{workspace.generatingNews ? 'Getting news…' : 'Refresh'}</button>
        </div>
      </header>

      {preference && preference.topics.length > 0 && <div className="chips" role="group" aria-label="Filter by topic">
        {['', ...preference.topics].map((topic) => <button key={topic || 'all'} className="chip" aria-pressed={selectedTopic === topic} onClick={() => { setChosen(null); workspace.chooseTopic(topic) }}>{topic || 'For you'}</button>)}
      </div>}

      {showSummary && latestDigest && <section className="card panel">
        <h2>Summary for {new Date(`${latestDigest.digest_date}T00:00:00`).toLocaleDateString(undefined, { day: 'numeric', month: 'long' })}</h2>
        <RichText text={latestDigest.content} />
      </section>}

      {workspace.generatingNews && <Loading label="Reading and checking today's news" />}

      {noTopics ? <EmptyState title="Pick your topics first" body="Choose what you care about and we will write your short news." action={<Link className="button" to="/app/topics">Choose topics</Link>} />
        : articles.length === 0 ? (workspace.busy.has('news') ? <Loading label="Loading stories" /> : !workspace.generatingNews && <EmptyState title="No stories yet" body="Press Refresh to get the latest news for your topics." />)
        : wide ? current && <StoryCard key={current.id} article={current} eager />
        : <div className="feed" ref={feed}>{articles.map((article, index) => <div key={article.id} data-index={index} className="slide"><StoryCard article={article} eager={index === 0} /></div>)}</div>}
    </div>

    {wide && <aside className="aside">
      <form className="ask-inline" onSubmit={ask}>
        <input className="input" value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Ask anything" aria-label="Ask anything" maxLength={500} />
        <button className="button" aria-label="Ask"><Icon name="search" /></button>
      </form>
      {articles.length > 1 && <>
        <h2>More stories</h2>
        {articles.filter((item) => item.id !== current?.id).map((item) => <button key={item.id} className="card row" onClick={() => { setChosen(item.id); window.scrollTo({ top: 0, behavior: 'smooth' }) }}>
          <Picture src={item.image_url} />
          <span><strong>{item.title}</strong><small>{item.topic}</small></span>
        </button>)}
      </>}
    </aside>}
  </div>
})
