import type { ReactNode } from 'react'

export function EmptyState({ title, body, action }: { title: string; body: string; action?: ReactNode }) {
  return <div className="card empty"><h2>{title}</h2><p>{body}</p>{action}</div>
}

export function Loading({ label = 'Loading' }: { label?: string }) {
  return <div className="card skeleton" role="status"><strong>{label}</strong><i /><i /><i /></div>
}
