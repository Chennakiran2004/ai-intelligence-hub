import { lazy, Suspense } from 'react'

const Markdown = lazy(() => import('./Markdown'))

export function RichText({ text }: { text: string }) {
  return <Suspense fallback={<p>Loading…</p>}><Markdown text={text} /></Suspense>
}
