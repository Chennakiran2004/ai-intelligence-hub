export const safeUrl = (url: string) => /^https?:\/\//i.test(url)

export function domain(url: string) {
  try { return new URL(url).hostname.replace(/^www\./, '') } catch { return 'source' }
}

export function timeAgo(value: string) {
  const minutes = Math.round((Date.now() - new Date(value).getTime()) / 60000)
  if (minutes < 60) return `${Math.max(1, minutes)} min ago`
  if (minutes < 60 * 24) return `${Math.round(minutes / 60)} h ago`
  return new Date(value).toLocaleDateString(undefined, { day: 'numeric', month: 'short' })
}
