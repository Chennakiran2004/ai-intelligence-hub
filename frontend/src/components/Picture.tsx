import { useEffect, useState } from 'react'

export function Picture({ src, alt = '', className = '', eager = false }: { src?: string; alt?: string; className?: string; eager?: boolean }) {
  const [failed, setFailed] = useState(false)
  useEffect(() => setFailed(false), [src])
  if (src && !failed) {
    return <img className={`picture ${className}`} src={src} alt={alt} loading={eager ? 'eager' : 'lazy'} decoding="async" referrerPolicy="no-referrer" onError={() => setFailed(true)} />
  }
  return <svg className={`picture ${className}`} viewBox="0 0 400 240" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
    <rect width="400" height="240" fill="var(--soft)" />
    <circle cx="312" cy="62" r="34" fill="var(--sand)" />
    <path d="M0 190Q100 130 200 180T400 160V240H0Z" fill="var(--sand)" />
    <path d="M0 220Q120 170 240 210T400 205V240H0Z" fill="var(--rose)" />
  </svg>
}
