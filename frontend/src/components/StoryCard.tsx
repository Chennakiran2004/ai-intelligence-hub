import { observer } from 'mobx-react-lite'
import { useNavigate } from 'react-router-dom'
import { Icon } from './Icon'
import { Picture } from './Picture'
import { FactCheckList } from './FactCheck'
import { useStores } from '../stores/context'
import { domain, safeUrl, timeAgo } from '../utils'
import type { NewsArticle } from '../types/api'

const checkLabel: Record<string, string> = {
  supported: 'Claims supported',
  contradicted: 'A claim is disputed',
  unverified: 'Not confirmed yet',
}

export const StoryCard = observer(function StoryCard({ article, eager }: { article: NewsArticle; eager?: boolean }) {
  const { workspace } = useStores()
  const navigate = useNavigate()
  const url = safeUrl(article.url) ? article.url : undefined

  const share = async () => {
    try {
      if (navigator.share) await navigator.share({ title: article.title, url: article.url })
      else { await navigator.clipboard.writeText(article.url); workspace.say('Link copied.') }
    } catch {  }
  }

  return <article className="card story">
    <Picture src={article.image_url} eager={eager} />
    <div className="story-body">
      <div className="label">{article.topic} · {timeAgo(article.published_at || article.created_at)}</div>
      <h2>{article.title}</h2>
      <p className="story-summary">{article.summary}</p>
      {article.key_takeaway && <p className="takeaway"><strong>Why it matters:</strong> {article.key_takeaway}</p>}
      {url && <a className="story-source" href={url} target="_blank" rel="noreferrer">Full story at {domain(url)}</a>}
      {checkLabel[article.verification_status] && <details className="checks">
        <summary><span className={`badge badge-${article.verification_status}`}>{checkLabel[article.verification_status]}</span> How we checked</summary>
        <FactCheckList claims={article.fact_check} />
        {article.source_credibility.category && <p className="muted">Publisher: {article.source_credibility.category}. {article.source_credibility.explanation}</p>}
      </details>}
      <div className="story-actions">
        <button className="button secondary" onClick={() => void workspace.toggleSaved(article)} aria-pressed={article.saved}><Icon name="saved" filled={article.saved} />{article.saved ? 'Saved' : 'Save'}</button>
        <button className="button secondary" onClick={() => void share()}><Icon name="share" />Share</button>
        <button className="button" onClick={() => navigate('/app/ask', { state: { question: `Explain this news: ${article.title}`, run: true } })}>Explain this</button>
      </div>
    </div>
  </article>
})
